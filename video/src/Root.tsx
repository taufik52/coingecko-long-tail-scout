import { Composition } from "remotion";
import { ScoutDemoFull } from "./ScoutDemoFull";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition
        id="ScoutDemo"
        component={ScoutDemoFull}
        durationInFrames={2100}
        fps={30}
        width={1280}
        height={720}
        defaultProps={{}}
      />
    </>
  );
};
