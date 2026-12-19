export type Vec3 = readonly [number, number, number];

export type ScreenId = "monitor" | "laptop" | "tablet" | "phone";

export type ChapterId = "intro" | "about" | "services" | "process" | "projects" | "contact";

export type PanelSide = "left" | "right" | "center";

/** A fixed camera position, or a position derived from a device screen in the scene. */
export type CameraStop =
    | { kind: "free"; position: Vec3; target: Vec3 }
    | {
          kind: "screen";
          screen: ScreenId;
          /** metres in front of the screen */
          distance: number;
          /** sideways shift of the look target, in metres, to leave room for the text panel */
          shift: number;
          /** extra height of the camera above the screen's normal line, in metres */
          lift: number;
      };

export type Chapter = {
    id: ChapterId;
    clock: string;
    panel: PanelSide;
    camera: CameraStop;
};
