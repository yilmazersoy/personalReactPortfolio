import { useState } from "react";
import { MOBILE_QUERY } from "../lib/constants";
import type { QualityTier } from "../three/quality";

/** Starts low on small screens; the 3D scene can drop to low when the frame rate falls. */
export function useQualityTier() {
    const [tier, setTier] = useState<QualityTier>(() =>
        window.matchMedia(MOBILE_QUERY).matches ? "low" : "high",
    );
    return { tier, lower: () => setTier("low") };
}
