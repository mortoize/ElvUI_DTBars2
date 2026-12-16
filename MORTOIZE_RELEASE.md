# ElvUI_DTBars2 2026.12.16-Mortoize-RC2

Fixes the DTBars2 options error caused by the old screenwidth/screenheight field names. New and existing panel size/offset controls now use the native ElvUI7 screenWidth/screenHeight fields, retaining the Eyefinity offset limit. Existing settings, native panel ownership and confirmation flows remain unchanged.

Source and actual-ZIP regressions run the real plugin options event and AceConfig validation with native UIScale dimensions, ordinary/scaled/multi-monitor resolutions and panel editing/creation/deletion callbacks on both Lua engines. Reviewed with core7.01 Mortoize RC3 (commit cfd643ff); compatibility uses the documented API1 capability, not matching RC labels. Native acceptance pending; this remains a feature candidate.
