import { Circles } from "../components/Circles";
import { Closing } from "../components/Closing";
import { Divan } from "../components/Divan";
import { Masthead } from "../components/Masthead";
import { Rooms } from "../components/Rooms";

export default function Home() {
  return (
    <>
      <Masthead />
      <Rooms />
      <Divan />
      <Circles />
      <Closing />
    </>
  );
}
