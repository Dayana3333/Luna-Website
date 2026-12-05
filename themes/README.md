# Themes and outfits

The original appearance is the `classic` theme. `getActiveTheme` in
`config/themes.js` selects the Christmas theme from December 1 through 31 using
the browser's local date, then returns to classic automatically. Set
`THEME_OVERRIDE` to `'classic'` or `'christmas'` to force either theme while
testing; set it back to `null` for the calendar schedule.

To add a seasonal theme, add its day/night backgrounds and default pet outfit to
`THEMES`, put its image assets in a matching folder under `themes/`, and add
theme-specific styling under its `data-theme` selector in `style/style.css`.
The existing classic backgrounds and palette remain the fallback.

To add an outfit, add its shop entry to `OutfitItemsData` and map its idle,
sleep, feed, water, and pet images in `OutfitAssets` in `config/config.js`.
Outfits are filtered and sorted in their own shop tab using the existing search
and sort controls.

Purchased and equipped outfits are saved in browser local storage, keyed by
the active guild or channel. They persist across reloads in that browser; the
current save API does not synchronize wardrobe ownership or equipment across
devices.
