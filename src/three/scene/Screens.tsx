import { useEffect, useLayoutEffect, useMemo } from "react";
import { useTexture } from "@react-three/drei";
import { MeshBasicMaterial, SRGBColorSpace, type Mesh, type Object3D } from "three";
import { ASSETS } from "../../lib/assets";
import { PALETTE } from "../palette";
import type { ScreenId } from "../../types/story";

type ScreensProps = {
    nodes: Record<string, Object3D>;
    anisotropy: number;
};

const SCREEN_IDS: ScreenId[] = ["monitor", "laptop", "tablet", "phone"];

/** Puts the screen images (public/screens) on the device screens of the desk scene. */
export function Screens({ nodes, anisotropy }: ScreensProps) {
    const textures = useTexture(ASSETS.screens, (loaded) => {
        (Array.isArray(loaded) ? loaded : [loaded]).forEach((map) => {
            map.flipY = false; // glTF UV convention
            map.colorSpace = SRGBColorSpace;
            map.anisotropy = anisotropy; // applied once, when the images load
            map.needsUpdate = true;
        });
    });

    const materials = useMemo(() => {
        return SCREEN_IDS.map((id) => {
            const material = new MeshBasicMaterial({ map: textures[id], toneMapped: false });
            material.color.setScalar(PALETTE.screenGlow);
            return { id, material };
        });
    }, [textures]);

    useLayoutEffect(() => {
        materials.forEach(({ id, material }) => {
            const mesh = nodes[`screen_${id}`] as Mesh | undefined;
            if (mesh) mesh.material = material;
        });
    }, [materials, nodes]);

    useEffect(() => () => materials.forEach(({ material }) => material.dispose()), [materials]);

    return null;
}
