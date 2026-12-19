// 3D colours. LED and screen light stay white: no purple or orange light in the scene.
export const PALETTE = {
    background: "#040406",
    ledWhite: "#ebf4ff",
    lampWhite: "#f4f6ff",
    ambient: "#9aa4b8",
    /** brightness multiplier for screen images, above 1 so bloom picks them up */
    screenGlow: 1.1,
} as const;
