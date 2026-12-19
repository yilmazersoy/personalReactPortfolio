export type QualityTier = "high" | "low";

type QualitySettings = {
    dpr: [number, number];
    bloom: boolean;
    multisampling: number;
    anisotropy: number;
};

export const QUALITY: Record<QualityTier, QualitySettings> = {
    high: { dpr: [1, 2], bloom: true, multisampling: 4, anisotropy: 8 },
    low: { dpr: [1, 1.5], bloom: false, multisampling: 0, anisotropy: 2 },
};

export const BLOOM = {
    intensity: 0.75,
    threshold: 1.0,
    smoothing: 0.25,
} as const;
