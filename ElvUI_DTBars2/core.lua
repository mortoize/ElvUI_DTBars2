local E, L, V, P, G = unpack(ElvUI);
local AddOnName, Engine = ...

local DT = E:GetModule('DataTexts')
local DB = E:NewModule('DTBars2', 'AceTimer-3.0', 'AceHook-3.0', 'AceEvent-3.0')

--cache
--GLOBALS: CreateFrame, hooksecurefunc, LibStub, ElvDB
local _G = _G
local ACCEPT, CANCEL = ACCEPT, CANCEL
local pairs, tinsert, type, error, format, collectgarbage = pairs, tinsert, type, error, format, collectgarbage
local tcopy = table.copy
local IsInInstance = IsInInstance
local ReloadUI = ReloadUI
local InCombatLockdown = InCombatLockdown
local UnitInVehicle = UnitInVehicle

P['dtbars'] = {}
G['dtbars'] = {}
G['dtbarsSetup'] = {
	['advanced'] = false,
	['name'] = "",
	['anchor'] = "CENTER",
	['point'] = "CENTER",
	['x'] = 0,
	['y'] = 0,
	['slots'] = 3,
	['growth'] = 'HORIZONTAL',
	['width'] = 300,
	['height'] = 22,
	['strata'] = "LOW",
	['transparent'] = false,
	['hide'] = false,
	['mouseover'] = false,
	['combatHide'] = false,
	['vehicleHide'] = false,
	['border'] = true,
}

DB.DefaultPanel = {
	['enable'] = true,
	['growth'] = 'HORIZONTAL',
	['width'] = 300,
	['height'] = 22,
	['transparent'] = false,
	['mouseover'] = false,
	['combatHide'] = false,
	['vehicleHide'] = false,
	['border'] = true,
}


E.PopupDialogs["DT_Slot_Changed"] = {
	button1 = ACCEPT,
	button2 = CANCEL,
	timeout = 0,
	whileDead = 1,
	hideOnEscape = false,
}

E.PopupDialogs["DT_Panel_Add"] = {
	text = L["Are you sure you want to create a panel with those parameters?\nThis action will require a reload."],
	button1 = ACCEPT,
	button2 = CANCEL,
	OnAccept = function() local s = E.global.dtbarsSetup; DB:InsertPanel(s.name, s.slots, s.growth, s.width, s.transparent, s.anchor, s.point, s.x, s.y, s.strata, s.hide, s.border); ReloadUI() end,
	timeout = 0,
	whileDead = 1,
	hideOnEscape = false,
}

E.PopupDialogs["DT_Panel_Delete"] = {
	text = L["Deleting the panel will erase all it's setting and you'll not be able to restore them. Continue?"],
	button1 = ACCEPT,
	button2 = CANCEL,
	timeout = 0,
	whileDead = 1,
	hideOnEscape = false,
}


-- Native ElvUI7 owns frames, numeric slots, LDB callbacks and mover lifecycle.
-- DTBars2 contributes only its panel definitions and profile presentation.
function DB:ProfileHandle(name,data)
 E.db.dtbars=E.db.dtbars or{}
 E.db.dtbars[name]=E:CopyTable(E.db.dtbars[name],DB.DefaultPanel,true)
 local old=E.db.dtbars[name]
 E.db.datatexts.panels[name]=E.db.datatexts.panels[name]or{}
 local panel=E.db.datatexts.panels[name];panel.enable=old.enable~=false
 for i=1,data.slots do panel[i]=panel[i]or''end
 local def=E.global.datatexts.customPanels[name]
 if def and not def.mortoizeLegacyDTBars then error('DTBars panel name belongs to another provider: '..name)end
 def=def or E:CopyTable({},G.datatexts.newPanelInfo)
 def.numPoints=data.slots;def.frameStrata=data.strata or'LOW';def.backdrop=data.hide~=true
 def.mortoizeLegacyDTBars=true;E.global.datatexts.customPanels[name]=def
 local mover='DTPanel'..name..'Mover';E.db.movers=E.db.movers or{}
 if not E.db.movers[mover]then
  E.db.movers[mover]=(data.anchor or'CENTER')..',ElvUIParent,'..(data.point or'CENTER')..','..(data.x or 0)..','..(data.y or 0)
 end
end
function DB:InsertPanel(name,slots,growth,width,transparent,anchor,point,x,y,strata,hide,border)
 if type(name)~='string'or not name:match('^[%w_]+$')or #name>80 then error('Invalid panel name.')end
 if not slots or slots<1 or slots>5 or slots%1~=0 then error('Panels support one to five datatexts.')end
 if E.global.dtbars[name]or E.global.datatexts.customPanels[name]then error('Panel already exists: '..name)end
 E.global.dtbars[name]={slots=slots,anchor=anchor,point=point,x=x,y=y,strata=strata,hide=hide}
 -- New definitions are shared, presentation is initialized in the active
 -- profile only. Other profiles receive defaults on first activation.
 E.db.dtbars[name]={enable=true,growth=growth,width=width,height=E.global.dtbarsSetup.height or 22,transparent=transparent,border=border}
 DB:Update()
end
function DB:DeletePanel(name)
 if InCombatLockdown()then E:StaticPopup_Show('GLOBAL_RL');return end
 DT:ReleasePanel(name);E.global.dtbars[name]=nil;E.global.datatexts.customPanels[name]=nil
 for _,profile in pairs(ElvDB.profiles)do
  if profile.dtbars then profile.dtbars[name]=nil end
  if profile.datatexts and profile.datatexts.panels then profile.datatexts.panels[name]=nil end
  if profile.movers then profile.movers[name..'_Mover']=nil;profile.movers['DTPanel'..name..'Mover']=nil end
 end
 ReloadUI()
end
function DB:ChangeSlots(name)
 local slots=E.global.dtbars[name].slots
 if slots<1 or slots>5 then error('Invalid slot count.')end
 for _,profile in pairs(ElvDB.profiles)do
  local panel=profile.datatexts and profile.datatexts.panels and profile.datatexts.panels[name]
  if panel then for i=slots+1,5 do panel[i]=nil end end
 end
 DB:Update()
end
function DB:Update()
 if InCombatLockdown()then self.pending=true;return end
 self.pending=nil
 for name,data in pairs(E.global.dtbars or{})do
  DB:ProfileHandle(name,data)
  if not DT.PanelPool.InUse[name]then DT:BuildPanelFrame(name)end
 end
 DT:LoadDataTexts()
end
DB.Resize=DB.Update;DB.ExtraDataBarSetup=DB.Update;DB.MouseOver=DB.Update
function DB:Initialize()
 if not(E.Mortoize and E.Mortoize.ProfileMigration)then error('DTBars2 requires the Mortoize ElvUI7 package.')end
 DB:RegisterEvent('PLAYER_REGEN_ENABLED',function()if DB.pending then DB:Update()end end)
 DB:Update()
 hooksecurefunc(E,'UpdateAll',function()DB:Update()end)
 LibStub('LibElvUIPlugin-1.0'):RegisterPlugin(AddOnName,DB.GetOptions)
end
E:RegisterModule(DB:GetName(),function()DB:Initialize()end)
