import { Environment, Lightformer } from "@react-three/drei";
import { ENVIRONMENT_INTENSITY } from "../lighting";
import { PALETTE } from "../palette";
import { SCENE_ANCHORS } from "../sceneAnchors";

const STRIPS = ["led_strip_back", "led_strip_right", "led_strip_front", "led_strip_left"] as const;

/**
 * Reflections and soft fill built from the room's own light shapes,
 * rendered locally (no downloaded HDRI). The monitor halo is deliberately left out:
 * as a large panel in the environment it mirrors on the parquet as a grey sheet.
 */
export function RoomEnvironment() {
    const bar = SCENE_ANCHORS.lights.bar_light;
    return (
        <Environment resolution={128} frames={1} environmentIntensity={ENVIRONMENT_INTENSITY}>
            {STRIPS.map((name) => {
                const strip = SCENE_ANCHORS.lights[name];
                return (
                    <Lightformer
                        key={name}
                        form="rect"
                        intensity={2.5}
                        color={PALETTE.ledWhite}
                        position={strip.position}
                        scale={[strip.size[0], 0.05, 1]}
                        target={[0, 0.3, 0]}
                    />
                );
            })}
            <Lightformer
                form="rect"
                intensity={3}
                color={PALETTE.lampWhite}
                position={bar.position}
                scale={[0.45, 0.03, 1]}
                target={[0, 0, 0.2]}
            />
        </Environment>
    );
}
