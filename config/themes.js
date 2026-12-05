export const THEME_OVERRIDE = null;

const THEMES = {
    classic: {
        id: 'classic',
        petOutfitId: 'classic',
        backgrounds: {
            day: [
                "url('imgs/daylight_wp_1.jpg')",
                "url('imgs/daylight_wp_2.png')",
            ],
            night: [
                "url('imgs/night_wp_1.jpg')",
                "url('imgs/night_wp_2.jpg')",
            ],
        },
    },
    christmas: {
        id: 'christmas',
        petOutfitId: 'christmas',
        backgrounds: {
            day: [
                "url('themes/christmas/morning.svg')",
                "url('themes/christmas/afternoon.svg')",
            ],
            night: [
                "url('themes/christmas/evening.svg')",
                "url('themes/christmas/midnight.svg')",
            ],
        },
    },
};

export function getActiveTheme(date = new Date(), override = THEME_OVERRIDE) {
    if (override && Object.prototype.hasOwnProperty.call(THEMES, override)) {
        return THEMES[override];
    }

    return date.getMonth() === 11 ? THEMES.christmas : THEMES.classic;
}
