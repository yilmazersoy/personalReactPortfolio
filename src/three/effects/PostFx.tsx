import { Bloom, EffectComposer, ToneMapping, Vignette } from "@react-three/postprocessing";
import { ToneMappingMode } from "postprocessing";
import { BLOOM, QUALITY, type QualityTier } from "../quality";

type PostFxProps = {
    tier: QualityTier;
};

/** Bloom only catches pixels brighter than 1 (LEDs, screens); tone mapping runs last. */
export function PostFx({ tier }: PostFxProps) {
    const settings = QUALITY[tier];
    if (!settings.bloom) {
        return (
            <EffectComposer multisampling={settings.multisampling}>
                <ToneMapping mode={ToneMappingMode.AGX} />
            </EffectComposer>
        );
    }
    return (
        <EffectComposer multisampling={settings.multisampling}>
            <Bloom
                mipmapBlur
                intensity={BLOOM.intensity}
                luminanceThreshold={BLOOM.threshold}
                luminanceSmoothing={BLOOM.smoothing}
            />
            <ToneMapping mode={ToneMappingMode.AGX} />
            <Vignette offset={0.3} darkness={0.55} />
        </EffectComposer>
    );
}
