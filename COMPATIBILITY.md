# ElvUI7 candidate compatibility

DTBars2 feature candidate: **2026.12.16-Mortoize-RC2**.
Reviewed core: **ElvUI7.01 / 2026.12.16-Mortoize-RC3**, commit
`cfd643ff2ae57318ceb2827c9b4d80b1e58c1503`.
It targets original WotLK 3.3.5a (12340 / Interface 30300), Lua 5.1 and LuaJIT.

When using ElvUI, install all three directories from the same Mortoize ElvUI
package: `ElvUI`, `ElvUI_Libraries`, `ElvUI_Options`. Remove the obsolete
`ElvUI_OptionsUI` directory after a complete backup. Required Mortoize API: **1**.
Standalone products retain their standalone behavior.

Pinned source family:

- [ElvUI 7.01, BigTerrick 4f7e28a5](https://github.com/BigTerrick/ElvUI/commit/4f7e28a5a26c5f462e64d339c493cc5fa8229e87)
- [AddOnSkins 1.07, BigTerrick 9e11ca10](https://github.com/BigTerrick/ElvUI_AddOnSkins/commit/9e11ca1097472a1ae058306b474bd3e2505aad6c)
- [Enhanced 1.06, BigTerrick 973e3cd1](https://github.com/BigTerrick/ElvUI_Enhanced/commit/973e3cd1c3f84494aa4feb3265db6369bff98fb7)

Compatibility requires the Mortoize ElvUI7 API1 panel adapter, not matching RC
labels. The previously reviewed companion RC1 packages remain compatible with
this DTBars2 RC2 and core RC3. The TOC cohort field records the original reviewed
ElvUI7 family. Exact installer and file SHA256 values are recorded in the
deployment receipt. Native upstream Version fields are retained in forks;
`X-Mortoize-Release` identifies the maintained fork candidate.

RC2 fixes options construction with the native `E.screenWidth` and
`E.screenHeight` fields, including new/existing panels and advanced offsets.
The numeric Eyefinity offset limit is retained. The screen values remain owned
and refreshed by the core; DTBars2 only reads them while building its options.
No saved profile/global setting is rewritten by opening the options. Native
panel ownership, profile storage and creation/deletion confirmations are retained.
Source and extracted-ZIP regressions invoke the actual LibElvUIPlugin options
event, AceConfig validator and native UIScale producer on Lua5.1 and LuaJIT.

Profile conversion retains the first original ElvUI6 snapshot. RoleUISync
retains original templates/states and derives apply views. Its new export payload
uses schema2 (RUI1 transport and Graph1 storage remain unchanged). Older binaries
cannot read those new exports. Before any downgrade, restore the complete matching
addon package and its pre-upgrade WTF backup while the game is closed.

Offline source/installer verification and ingame acceptance are separate.
This is a feature-branch test candidate, not an accepted stable release.
