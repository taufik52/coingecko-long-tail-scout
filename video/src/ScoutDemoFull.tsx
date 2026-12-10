import { AbsoluteFill, Sequence } from "remotion";
import {
  SlideHow,
  SlideProblem,
  SlideResults,
  SlideRun,
  SlideTitle,
} from "./ScoutDemo";

export const ScoutDemoFull: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0d1117" }}>
      <Sequence from={0} durationInFrames={240}>
        <SlideTitle />
      </Sequence>
      <Sequence from={240} durationInFrames={330}>
        <SlideProblem />
      </Sequence>
      <Sequence from={570} durationInFrames={480}>
        <SlideHow />
      </Sequence>
      <Sequence from={1050} durationInFrames={600}>
        <SlideResults />
      </Sequence>
      <Sequence from={1650} durationInFrames={450}>
        <SlideRun />
      </Sequence>
    </AbsoluteFill>
  );
};
