// English text of the course. Same ids as lessons.ts; icons and highlights come from the Hebrew modules.
// On-screen labels stay in Hebrew in the screenshots, so they are quoted in translation.
export interface EnStep { id: string; title: string; script: string; tip?: string; warning?: string }
export interface EnModule { id: string; title: string; intro?: string; steps: EnStep[] }

// Translated once the Hebrew transcript is approved; until then localized.ts falls back to Hebrew.
export const modulesEn: EnModule[] = [];
