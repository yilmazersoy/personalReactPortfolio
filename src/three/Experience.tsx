import { Suspense } from "react";
import { Canvas } from "@react-three/fiber";
import { PerformanceMonitor } from "@react-three/drei";
import { CAMERA_FAR, CAMERA_FOV, CAMERA_NEAR } from "../lib/constants";
import { useQualityTier } from "../hooks/useQualityTier";
import { CameraRig } from "./camera/CameraRig";
import { CAMERA_STOPS } from "./camera/cameraStops";
import { PostFx } from "./effects/PostFx";
import { PALETTE } from "./palette";
import { QUALITY } from "./quality";
import { DeskScene } from "./scene/DeskScene";
import { Lights } from "./scene/Lights";
import { RoomEnvironment } from "./scene/RoomEnvironment";
import { SceneReady } from "./scene/SceneReady";

type ExperienceProps = {
    reducedMotion: boolean;
};

/** The fixed 3D backdrop of the page. Purely decorative: all content lives in the DOM. */
export function Experience({ reducedMotion }: ExperienceProps) {
    const { tier, lower } = useQualityTier();
    const settings = QUALITY[tier];
    return (
        <div aria-hidden="true" className="pointer-events-none fixed inset-0">
            <Canvas
                flat
                dpr={settings.dpr}
                gl={{ antialias: false, powerPreference: "high-performance" }}
                camera={{
                    fov: CAMERA_FOV,
                    near: CAMERA_NEAR,
                    far: CAMERA_FAR,
                    position: CAMERA_STOPS[0].position.toArray(),
                }}
            >
                <color attach="background" args={[PALETTE.background]} />
                <PerformanceMonitor onDecline={lower} />
                <Suspense fallback={null}>
                    <DeskScene anisotropy={settings.anisotropy} />
                    <RoomEnvironment />
                    <SceneReady />
                </Suspense>
                <Lights />
                <CameraRig reducedMotion={reducedMotion} />
                <PostFx tier={tier} />
            </Canvas>
        </div>
    );
}
