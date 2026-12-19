import { useGLTF } from "@react-three/drei";
import { ASSETS } from "../../lib/assets";
import { Screens } from "./Screens";

type DeskSceneProps = {
    anisotropy: number;
};

/** The room, desk and devices exported from Blender by art/blender/export_glb.py. */
export function DeskScene({ anisotropy }: DeskSceneProps) {
    const { scene, nodes } = useGLTF(ASSETS.deskScene, ASSETS.dracoDecoder);
    return (
        <>
            <primitive object={scene} />
            <Screens nodes={nodes} anisotropy={anisotropy} />
        </>
    );
}

useGLTF.preload(ASSETS.deskScene, ASSETS.dracoDecoder);
