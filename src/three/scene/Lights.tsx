import { useLayoutEffect, useRef } from "react";
import { RectAreaLightUniformsLib } from "three/examples/jsm/lights/RectAreaLightUniformsLib.js";
import type { RectAreaLight } from "three";
import { AMBIENT_INTENSITY, AREA_LIGHTS, type LightAnchor } from "../lighting";
import { PALETTE } from "../palette";
import { SCENE_ANCHORS } from "../sceneAnchors";

RectAreaLightUniformsLib.init();

type AreaLightProps = {
    anchor: LightAnchor;
    intensity: number;
    minHeight: number;
};

function AreaLight({ anchor, intensity, minHeight }: AreaLightProps) {
    const ref = useRef<RectAreaLight>(null);
    const { position, direction, size } = SCENE_ANCHORS.lights[anchor];

    useLayoutEffect(() => {
        ref.current?.lookAt(
            position[0] + direction[0],
            position[1] + direction[1],
            position[2] + direction[2],
        );
    }, [position, direction]);

    return (
        <rectAreaLight
            ref={ref}
            position={position}
            width={size[0]}
            height={Math.max(size[1], minHeight)}
            intensity={intensity}
            color={PALETTE.ledWhite}
        />
    );
}

export function Lights() {
    return (
        <>
            <ambientLight intensity={AMBIENT_INTENSITY} color={PALETTE.ambient} />
            {AREA_LIGHTS.map((light) => (
                <AreaLight key={light.anchor} {...light} />
            ))}
        </>
    );
}
