"""
Scoring and Resolution

Stateless class with static methods for calculating meter match scores
and resolving dominant meters.
"""

import math
from collections import Counter, defaultdict
from typing import Dict, List, TYPE_CHECKING

if TYPE_CHECKING:
    from aruuz.models import LineScansionResult, LineScansionResultFuzzy

from .explain_logging import get_explain_logger

from aruuz.meters import METERS, METERS_VARIED, RUBAI_METERS, SPECIAL_METERS, SPECIAL_METER_NAMES, meter_index, afail

# Usual classical bahrs. The names are the meters ahang marks as canonical:
# bahrs that whole poems are written in, counted on ahang's Ghalib and Iqbal
# corpus. Every key is a full name from METER_NAMES. رمل مثمن محذوف keeps the
# higher weight this engine already gave it. Accepted variants of one bahr
# share the same weight.

# A regular bahr that fits at least 75% of a poem's scanned misras is the
# poem's bahr, even if Hindi or Zamzama fits more of them. Scanned misras
# are the misras that matched at least one meter.
POEM_REGULAR_SHARE = 0.75
METER_PREFERENCE = {
    "رمل مثمن محذوف": 3.0,
    "ہزج مثمن سالم": 1.0,
    "ہزج مثمن اخرب سالم": 1.0,
    "ہزج مثمن اخرب مکفوف محذوف": 1.0,
    "ہزج مسدس محذوف": 1.0,
    "ہزج مسدس اخرب مقبوض محذوف": 1.0,
    "ہزج مسدس اخرم اشتر محذوف": 1.0,
    "رجز مثمن سالم": 1.0,
    "رجز مثمن مطوی مخبون": 1.0,
    "رمل مثمن مخبون محذوف مقطوع": 1.0,
    "رمل مثمن سالم مخبون محذوف": 1.0,
    "رمل مثمن مشکول": 1.0,
    "رمل مسدس محذوف": 1.0,
    "متقارب مثمن سالم": 1.0,
    "متقارب مثمن محذوف": 1.0,
    "متقارب مربع اثلم سالم مضاعف": 1.0,
    "کامل مثمن سالم": 1.0,
    "مضارع مثمن اخرب": 1.0,
    "مضارع مثمن اخرب مکفوف محذوف": 1.0,
    "مضارع مثمن اخرب محذوف": 1.0,
    "مجتث مثمن مخبون محذوف مسکن": 1.0,
    "مجتث مثمن مخبون محذوف": 1.0,
    "منسرح مثمن مطوی مکسوف": 1.0,
    "خفیف مسدس مخبون محذوف مقطوع": 1.0,
    "خفیف مسدس مخبون محذوف": 1.0,
    "جمیل مثمن سالم": 1.0,
}

# Accepted variants of one regular bahr. These are the Ghalib scorer
# families G5, G8, G9, G11 and G19: the fa'ilun / fa'lun endings and
# the matching hazaj pair.
REGULAR_BAHR_FAMILIES = (
    frozenset({
        "رمل مثمن مخبون محذوف مقطوع",
        "رمل مثمن سالم مخبون محذوف",
    }),
    frozenset({
        "خفیف مسدس مخبون محذوف مقطوع",
        "خفیف مسدس مخبون محذوف",
    }),
    frozenset({
        "مجتث مثمن مخبون محذوف مسکن",
        "مجتث مثمن مخبون محذوف",
    }),
    frozenset({
        "رمل مسدس مخبون محذوف مسکن",
        "رمل مسدس مخبون محذوف",
    }),
    frozenset({
        "ہزج مسدس اخرب مقبوض محذوف",
        "ہزج مسدس اخرم اشتر محذوف",
    }),
)

_NAME_TO_GROUP: Dict[str, str] = {}
for _family in REGULAR_BAHR_FAMILIES:
    _family_key = sorted(_family)[0]
    for _name in _family:
        _NAME_TO_GROUP[_name] = _family_key

_SPECIAL_GROUP_KEYS = set()
for _name in SPECIAL_METER_NAMES:
    _special_key = _name.split("/", 1)[0].strip()
    _NAME_TO_GROUP[_name] = _special_key
    _SPECIAL_GROUP_KEYS.add(_special_key)


def bahr_group_key(meter_name: str) -> str:
    """Return the dominance group for a meter name."""
    return _NAME_TO_GROUP.get(meter_name, meter_name)


def _line_identity(item: 'LineScansionResult'):
    """Stable line id, or None when the caller supplied no line identity."""
    if item.line_index >= 0:
        return ("index", item.line_index)
    if item.original_line:
        return ("text", item.original_line)
    return None


def _representative_name(members: List['LineScansionResult'], use_misras: bool) -> str:
    """
    Pick the name that stands for a group: the one fitting the most misras,
    then the one with the most scan paths, then METER_PREFERENCE.
    """
    paths = Counter(item.meter_name for item in members)
    lines: Dict[str, set] = defaultdict(set)
    if use_misras:
        for item in members:
            line_id = _line_identity(item)
            if line_id is not None:
                lines[item.meter_name].add(line_id)

    def rank(name: str):
        order = -SPECIAL_METER_NAMES.index(name) if name in SPECIAL_METER_NAMES else 0
        return (
            len(lines[name]),
            paths[name],
            METER_PREFERENCE.get(name, 0.0),
            order,
        )

    return max(paths, key=rank)


def _pick_regular_group(
    regular_groups: List[str],
    group_count,
    group_members: Dict[str, List['LineScansionResult']],
) -> str:
    """Highest count wins; ties go to METER_PREFERENCE, then the first seen."""
    best = max(group_count(group) for group in regular_groups)
    tied = [group for group in regular_groups if group_count(group) == best]
    return max(
        tied,
        key=lambda group: max(
            METER_PREFERENCE.get(item.meter_name, 0.0)
            for item in group_members[group]
        ),
    )


def _pick_special_group(special_groups: List[str], group_count) -> str:
    best = max(group_count(group) for group in special_groups)
    tied = [group for group in special_groups if group_count(group) == best]
    if len(tied) == 1:
        return tied[0]
    if "بحرِ ہندی" in tied:
        return "بحرِ ہندی"
    return tied[0]


def _fallback_pool(meter_names: List[str]) -> List[str]:
    """Names eligible when no bahr fits more than one misra.

    A regular bahr is preferred to a Hindi or Zamzama meter. Among those,
    a usual classical bahr is preferred to a rarer one.
    """
    regular = [name for name in meter_names if name not in SPECIAL_METER_NAMES]
    pool = regular or meter_names
    usual = [name for name in pool if METER_PREFERENCE.get(name, 0.0) > 0.0]
    return usual or pool


def _score_fallback_meter(results: List['LineScansionResult']) -> str:
    """Choose a bahr when no group fits more than one misra.

    Usual classical bahrs are considered before the foot-match score, so a
    rarer bahr does not win a single line only by matching more feet.
    """
    meter_names = []
    for item in results:
        if item.meter_name and item.meter_name not in meter_names:
            meter_names.append(item.meter_name)
    if not meter_names:
        return ""

    meter_names = _fallback_pool(meter_names)
    explain_logger = get_explain_logger()
    scores = [0.0] * len(meter_names)
    for i, meter_name in enumerate(meter_names):
        for item in results:
            if item.meter_name == meter_name:
                scores[i] += MeterResolver.calculate_score(meter_name, item.feet)
        explain_logger.info(
            f"DECISION | Dominance scoring | Meter '{meter_name}': score {scores[i]}"
        )

    max_score = max(scores)
    candidates = [
        meter_name
        for score, meter_name in zip(scores, meter_names)
        if score == max_score
    ]
    if len(candidates) == 1:
        final_meter = candidates[0]
    else:
        final_meter = max(
            candidates,
            key=lambda meter_name: METER_PREFERENCE.get(meter_name, 0.0),
        )
    scores_str = ", ".join(
        f"{meter_name}={score}" for meter_name, score in zip(meter_names, scores)
    )
    explain_logger.info(
        f"SELECT | Dominance | Selected '{final_meter}' | Scores: {scores_str}"
    )
    return final_meter


class MeterResolver:
    """
    Stateless class for scoring and resolving meters.
    
    All methods are static methods (pure logic).
    """
    
    @staticmethod
    def calculate_score(meter: str, line_feet: str) -> int:
        """
        Calculate score for how well a line matches a meter.
        
        This method evaluates how well a poetry line's feet match against all
        variants of a given meter pattern. It parses the line's feet, retrieves
        all meter variants for the given meter name, and evaluates each variant
        separately to find the best match.
        
        The score represents the number of feet that match in the correct order
        against the best matching meter variant. Each meter variant is evaluated
        independently, and the maximum score across all variants is returned.
        
        Args:
            meter: Meter name string (e.g., "مفعولن مفعولن مفعولن مفعولن")
            line_feet: Space-separated string of feet from the scanned line
                      (e.g., "مفعولن مفعولن مفعولن مفعولن")
        
        Returns:
            Integer score representing the number of matching feet in correct order.
            Returns 0 if:
            - No meter variants found for the given meter name
            - No meter variant has matching length with the line
            - No feet match in order
            Otherwise returns the maximum score (1 to number of feet) across all variants.
        
        Note:
            This method evaluates each meter variant separately. A meter name may
            have multiple variants (e.g., with different '+' positions), and the
            score is calculated for each variant independently. The method requires
            that the line feet and meter feet have the same length (hard structural
            constraint) before evaluating the match.
        """
        meter_indices = meter_index(meter)

        if not meter_indices:
            return 0

        # Parse line feet (DO NOT deduplicate)
        line_arkaan = []
        for s in line_feet.split(' '):
            s = s.strip()
            if s:
                line_arkaan.append(s)

        best_score = 0

        # IMPORTANT CHANGE: evaluate EACH meter variant separately
        for m_idx in meter_indices:
            if m_idx >= len(METERS):
                continue

            # Get feet for THIS meter variant only
            meter_feet = []
            for s in afail(METERS[m_idx]).split(' '):
                s = s.strip()
                if s:
                    meter_feet.append(s)

            # Hard structural constraint
            if len(line_arkaan) != len(meter_feet):
                continue

            score = MeterResolver.ordered_match_count(line_arkaan, meter_feet)
            best_score = max(best_score, score)

        return best_score
    
    @staticmethod
    def ordered_match_count(line_feet: List[str], meter_feet: List[str]) -> int:
        """
        Count how many feet from line_feet appear in meter_feet in correct relative order.
        
        This method implements a greedy matching algorithm that counts consecutive
        matching feet starting from the beginning. It iterates through line_feet
        and tries to find each foot in meter_feet, maintaining the relative order.
        The matching stops at the first foot that cannot be found in the correct
        position, and returns the count of successfully matched feet up to that point.
        
        The algorithm ensures that:
        1. Feet must match exactly (string equality)
        2. Feet must appear in the same relative order in both lists
        3. Matching is greedy (each line foot is matched to the first available
           meter foot that hasn't been matched yet)
        4. Matching stops at the first failure (no backtracking)
        
        Args:
            line_feet: List of foot strings from the scanned poetry line
                      (e.g., ["مفعولن", "مفعولن", "فاعلن"])
            meter_feet: List of foot strings from the meter pattern
                       (e.g., ["مفعولن", "مفعولن", "مفعولن", "مفعولن"])
        
        Returns:
            Integer count of feet that matched in order (0 to len(line_feet)).
            Returns 0 if the first foot doesn't match, or the number of consecutive
            matching feet from the start of the list.
        
        Example:
            If line_feet = ["مفعولن", "مفعولن", "فاعلن"]
            and meter_feet = ["مفعولن", "مفعولن", "مفعولن", "مفعولن"]
            Returns 2 (first two feet match)
            
            If line_feet = ["مفعولن", "فاعلن", "مفعولن"]
            and meter_feet = ["مفعولن", "مفعولن", "فاعلن"]
            Returns 1 (only first foot matches, second doesn't match at position 1)
        """
        count = 0
        j = 0
        matches = []

        for f in line_feet:
            found_match = False
            while j < len(meter_feet):
                if f == meter_feet[j]:
                    count += 1
                    matches.append(f"'{f}' at position {j}")
                    j += 1
                    found_match = True
                    break
                j += 1
            if not found_match:
                # No match found for this foot, stop counting
                break
        return count
    
    @staticmethod
    def resolve_dominant_meter(results: List['LineScansionResult']) -> List['LineScansionResult']:
        """
        Consolidate multiple meter matches and return those in the dominant bahr.

        Algorithm:
        0. Count distinct misras when line identity is present; otherwise count
           scan paths. Callers should identify every result the same way, either
           all by line_index or all by original_line.
           Special meters are grouped by conceptual bahr. Accepted
           variants of one regular bahr are grouped as one family.
        1. A regular bahr that fits at least POEM_REGULAR_SHARE of the scanned
           misras is the poem's bahr, even if Hindi or Zamzama fits more.
           Scanned misras are the misras that matched at least one meter.
           Otherwise a special meter wins only when it fits strictly more
           misras than every regular group. A tie goes to the regular bahr.
        2. If no group has count > 1, fall back to score-based selection.
        3. Return every match whose name belongs to the winning group, with a
           match for the group's representative name first.
        
        Args:
            results: List of LineScansionResult objects (multiple matches per line)
            
        Returns:
            List of LineScansionResult objects for the dominant bahr group
        """
        if not results:
            return []

        use_misras = any(
            item.meter_name and _line_identity(item) is not None
            for item in results
        )
        group_lines: Dict[str, set] = defaultdict(set)
        group_members: Dict[str, List['LineScansionResult']] = {}
        for item in results:
            if not item.meter_name:
                continue
            group = bahr_group_key(item.meter_name)
            group_members.setdefault(group, []).append(item)
            line_id = _line_identity(item)
            if line_id is not None:
                group_lines[group].add(line_id)

        if not group_members:
            return []

        def group_count(group: str) -> int:
            if use_misras:
                return len(group_lines[group])
            return len(group_members[group])

        groups = list(group_members)
        regular_groups = [g for g in groups if g not in _SPECIAL_GROUP_KEYS]
        special_groups = [g for g in groups if g in _SPECIAL_GROUP_KEYS]
        best_regular = max((group_count(g) for g in regular_groups), default=0)
        best_special = max((group_count(g) for g in special_groups), default=0)

        scanned = 0
        if use_misras:
            scanned_lines = set()
            for lines in group_lines.values():
                scanned_lines.update(lines)
            scanned = len(scanned_lines)

        winning_group = None
        representative = ""
        if max(best_regular, best_special) > 1:
            regular_holds_poem = (
                use_misras
                and scanned > 0
                and best_regular >= POEM_REGULAR_SHARE * scanned
            )
            if best_special > best_regular and not regular_holds_poem:
                winning_group = _pick_special_group(special_groups, group_count)
            else:
                winning_group = _pick_regular_group(
                    regular_groups, group_count, group_members
                )
            representative = _representative_name(group_members[winning_group], use_misras)
            explain_logger = get_explain_logger()
            counts_str = ", ".join(
                f"{group}={group_count(group)}"
                for group in sorted(groups, key=group_count, reverse=True)
            )
            unit = "misras" if use_misras else "paths"
            explain_logger.info(
                f"SELECT | Dominance | Selected '{representative}' | "
                f"By {unit}: {counts_str}"
            )

        if winning_group is None:
            representative = _score_fallback_meter(results)
            if not representative:
                return []
            winning_group = bahr_group_key(representative)

        chosen = list(group_members[winning_group])
        lead = next(i for i, item in enumerate(chosen) if item.meter_name == representative)
        chosen.insert(0, chosen.pop(lead))
        return chosen
    
    @staticmethod
    def resolve_dominant_meter_fuzzy(results: List['LineScansionResultFuzzy']) -> List['LineScansionResultFuzzy']:
        """
        Consolidate fuzzy matching results and return only those matching the best meter.
        
        Algorithm (matching C# crunchFuzzy):
        1. Collect all unique meter names from results
        2. For each meter, calculate aggregate score using logarithmic averaging:
           score = exp(sum(log(scores)) / count) - subtract
           where subtract is the count of zero scores
        3. Handle score == 0 case (add 1 before log, increment subtract)
        4. Sort meters by score (lowest is best for Levenshtein distance)
        5. Select meter with best (lowest) score
        6. Filter results to return only those matching the selected meter
        7. Handle special IDs (-2 for rubai, < 0 for special meters)
        
        Args:
            results: List of LineScansionResultFuzzy objects (multiple matches per line)
            
        Returns:
            List of LineScansionResultFuzzy objects for the best meter only
        """
        if not results:
            return []
        
        # Collect unique meter names (matching C# logic)
        meter_names = []
        for item in results:
            if item.meter_name:
                # Check if already in list
                found = False
                for existing in meter_names:
                    if existing == item.meter_name:
                        found = True
                        break
                if not found:
                    meter_names.append(item.meter_name)
        
        if not meter_names:
            return []
        
        # Calculate aggregate score for each meter using logarithmic averaging
        scores = [0.0] * len(meter_names)
        for i, meter_name in enumerate(meter_names):
            score_sum = 0.0
            subtract = 0.0
            count = 0.0
            
            for item in results:
                if item.meter_name == meter_name:
                    if item.score == 0:
                        # Handle score == 0 case: add 1 before log, increment subtract
                        score_sum += math.log(item.score + 1)
                        count += 1.0
                        subtract += 1.0
                    else:
                        score_sum += math.log(item.score)
                        count += 1.0
            
            if count > 0:
                # Calculate aggregate: exp(sum(log(scores)) / count) - subtract
                scores[i] = math.exp(score_sum / count) - subtract
            else:
                scores[i] = float('inf')  # No scores, set to infinity
        
        # Sort scores and meter names together (maintain pairing)
        # Lower score is better for Levenshtein distance
        # Create parallel arrays like C# Array.Sort(scores, metes)
        paired = list(zip(scores, meter_names))
        paired.sort(key=lambda x: x[0])  # Sort by score (ascending)
        
        # Get the meter with best (lowest) score (first after sort, matching C# metes.First())
        final_meter = paired[0][1] if paired else ""
        
        if not final_meter:
            return []
        
        # Filter results: return only LineScansionResultFuzzy objects matching final_meter
        # Matching C# logic:
        # - If id == -2: match by meter name
        # - Else if meterIndex(finalMeter).Count > 0: match by id == Meters.id[meterIndex(finalMeter).First()]
        # - Special meters (id < -2) should also match by meter name
        filtered_results = []
        # Get meter indices for the final meter name (for regular meters)
        meter_indices = meter_index(final_meter)
        
        for item in results:
            if item.id == -2:
                # Rubai meter: match by meter name
                if item.meter_name == final_meter:
                    filtered_results.append(item)
            elif item.id < 0:
                # Special meter (id < -2): match by meter name
                if item.meter_name == final_meter:
                    filtered_results.append(item)
            elif meter_indices and len(meter_indices) > 0:
                # Regular or varied meter: match by meter ID using first index
                # In Python, id is the meter index itself, so check if it matches first index
                if item.id == meter_indices[0]:
                    filtered_results.append(item)
            else:
                # Fallback: if meter_index didn't find anything (e.g., varied meter),
                # match by meter name
                if item.meter_name == final_meter:
                    filtered_results.append(item)
        
        return filtered_results
