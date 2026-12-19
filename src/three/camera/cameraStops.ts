import { Vector3 } from "three";
import { CHAPTERS } from "../../story/chapters";
import { SCENE_ANCHORS } from "../sceneAnchors";
import type { Chapter } from "../../types/story";

export type ResolvedStop = { position: Vector3; target: Vector3 };

const UP = new Vector3(0, 1, 0);

/** Turns a chapter's camera description into a world-space position and look target. */
function resolveStop(chapter: Chapter): ResolvedStop {
    const cam = chapter.camera;
    if (cam.kind === "free") {
        return { position: new Vector3(...cam.position), target: new Vector3(...cam.target) };
    }
    const anchor = SCENE_ANCHORS.screens[cam.screen];
    const center = new Vector3(...anchor.center);
    const normal = new Vector3(...anchor.normal).normalize();
    // camera looks along -normal, so its right-hand side is (-normal) x up
    const right = new Vector3().crossVectors(normal, UP).negate().normalize();
    // a text panel on the left pushes the device to the right half of the frame, and vice versa
    const side = chapter.panel === "left" ? -1 : chapter.panel === "right" ? 1 : 0;
    const offset = right.multiplyScalar(side * cam.shift);
    const target = center.clone().add(offset);
    const position = center
        .clone()
        .addScaledVector(normal, cam.distance)
        .addScaledVector(UP, cam.lift)
        .add(offset);
    return { position, target };
}

export const CAMERA_STOPS: readonly ResolvedStop[] = CHAPTERS.map(resolveStop);
