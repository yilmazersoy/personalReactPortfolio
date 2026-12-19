import type { ScreenId } from "../types/story";

const BASE = import.meta.env.BASE_URL;

export const ASSETS = {
    cv: `${BASE}YilmazErsoy_FrontendDeveloper_CV.pdf`,
    deskScene: `${BASE}models/desk-scene.glb`,
    dracoDecoder: `${BASE}draco/`,
    poster: `${BASE}posters/desk-night.webp`,
    screens: {
        monitor: `${BASE}screens/monitor.webp`,
        laptop: `${BASE}screens/laptop.webp`,
        tablet: `${BASE}screens/tablet.webp`,
        phone: `${BASE}screens/phone.webp`,
    } satisfies Record<ScreenId, string>,
} as const;
