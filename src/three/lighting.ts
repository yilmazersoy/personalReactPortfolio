import type { SCENE_ANCHORS } from "./sceneAnchors";

export type LightAnchor = keyof typeof SCENE_ANCHORS.lights;

type AreaLightConfig = {
    anchor: LightAnchor;
    intensity: number;
    /** thin LED strips are widened so the light stays soft */
    minHeight: number;
};

// Temporary real-time lighting. Once the room's lighting is baked into lightmaps
// in Blender, this list shrinks to the lights that touch moving objects (max 4).
export const AREA_LIGHTS: AreaLightConfig[] = [
    { anchor: "led_monitor", intensity: 9, minHeight: 0 },
    { anchor: "bar_light", intensity: 22, minHeight: 0.06 },
    { anchor: "led_strip_back", intensity: 5, minHeight: 0.12 },
    { anchor: "led_desk", intensity: 6, minHeight: 0.08 },
];

export const AMBIENT_INTENSITY = 0.08;
export const ENVIRONMENT_INTENSITY = 0.3;
