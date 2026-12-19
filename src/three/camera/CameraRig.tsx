import { useLayoutEffect, useMemo, useRef } from "react";
import { useFrame, useThree } from "@react-three/fiber";
import { MathUtils, Vector3 } from "three";
import { CAMERA_DAMPING } from "../../lib/constants";
import { getStoryPosition } from "../../story/storyProgress";
import { CAMERA_STOPS } from "./cameraStops";

type CameraRigProps = {
    reducedMotion: boolean;
};

const LAST = CAMERA_STOPS.length - 1;

/** Moves the camera between chapter stops as the story scrolls. The only place the camera moves. */
export function CameraRig({ reducedMotion }: CameraRigProps) {
    const camera = useThree((state) => state.camera);
    const goal = useMemo(() => ({ position: new Vector3(), target: new Vector3() }), []);
    const lookAt = useRef(CAMERA_STOPS[0].target.clone());

    useLayoutEffect(() => {
        camera.position.copy(CAMERA_STOPS[0].position);
        camera.lookAt(lookAt.current);
    }, [camera]);

    useFrame((_, delta) => {
        const raw = getStoryPosition();
        const position = reducedMotion ? Math.round(raw) : raw;
        const index = Math.min(Math.floor(position), LAST - 1);
        const t = MathUtils.smootherstep(position - index, 0, 1);
        const from = CAMERA_STOPS[index];
        const to = CAMERA_STOPS[index + 1];
        goal.position.lerpVectors(from.position, to.position, t);
        goal.target.lerpVectors(from.target, to.target, t);

        // reduced motion: cut straight to the stop instead of gliding
        const alpha = reducedMotion ? 1 : 1 - Math.exp(-CAMERA_DAMPING * delta);
        camera.position.lerp(goal.position, alpha);
        lookAt.current.lerp(goal.target, alpha);
        camera.lookAt(lookAt.current);
    });

    return null;
}
