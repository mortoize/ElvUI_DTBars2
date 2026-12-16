"""Actual plugin options callback, native dimensions and AceConfig validation.

Frame drawing and AceAddon module creation use the explicit native_host boundary.
No legacy screenwidth/screenheight aliases are injected into the engine.
"""
import unittest
from bootstrap import ROOT, CORE, load, Lua51, LuaJIT, between


def options_host(rt):
    v = load(rt)
    v.execute('''
      E.PopupDialogs={};E.Options={type='group',name='ElvUI',args={}}
      function E:UpdateAll()end
      function E:RGBToHex()return '|cff00ff00'end
      function E:StaticPopup_Show(name)self.lastPopup=name end
      function IsInInstance()return false,'none'end
      function ReloadUI()reloaded=true end
      local original=E.GetModule
      function E:GetModule(name)return self.moduleMap[name]or original(self,name)end
      function GetAddOnMetadata(_,key)if key=='Version'then return '8.1.5.0015'end end
      optionsLoaded=false;function IsAddOnLoaded()return optionsLoaded end
      function geterrorhandler()return function(err)error(err)end end
      ACCEPT='Accept';CANCEL='Cancel';ADD='Add';ENABLE='Enable';DELETE='Delete'
      ADVANCED_OPTIONS='Advanced';UNKNOWN='Unknown'
      strmatch=string.match;strsub=string.sub;strlen=string.len
      local mt=getmetatable(UIParent).__index
      function mt:RegisterEvent(event)self.events=self.events or{};self.events[event]=true end
      function mt:UnregisterEvent(event)if self.events then self.events[event]=nil end end
      LibStub=nil
    ''')
    lib = CORE/'ElvUI_Libraries/Core'
    for path in ['LibStub/LibStub.lua','CallbackHandler-1.0/CallbackHandler-1.0.lua',
                 'Ace3/AceLocale-3.0/AceLocale-3.0.lua',
                 'Ace3/AceConfig-3.0/AceConfigRegistry-3.0/AceConfigRegistry-3.0.lua',
                 'LibElvUIPlugin-1.0/LibElvUIPlugin-1.0.lua']:
        v.execute((lib/path).read_text('utf-8-sig'))
    # LSM is not consumed by the Group/Header/Description constructors used here.
    v.execute("LibStub:NewLibrary('LibSharedMedia-3.0',99999)")
    v.execute((lib/'LibAceConfigHelper/LibAceConfigHelper.lua').read_text('utf-8-sig'))
    v.execute('''
      E.Libs.ACL=LibStub('AceLocale-3.0-ElvUI');E.Libs.ACH=LibStub('LibAceConfigHelper')
      E.global.general.locale='enUS'
      E.Libs.ACL:NewLocale('ElvUI','enUS',true,true)
    ''')
    v.execute((ROOT/'ElvUI_DTBars2/locales/english.lua').read_text('utf-8-sig'))
    text = (CORE/'ElvUI/Core/Modules/DataTexts/DataTexts.lua').read_text('utf-8-sig')
    v.execute('local E,DT,LSM=_G.E,_G.DT,_G.E.Libs.LSM;local pairs=pairs;local IsInInstance=IsInInstance\n'+
              between(text,'function DT:LoadDataTexts(', '\nfunction DT:PanelSizeChanged('))
    v.execute((ROOT/'ElvUI_DTBars2/core.lua').read_text('utf-8-sig'),'ElvUI_DTBars2',v.table())
    v.execute('''
      E.db.dtbars=M.copy(P.dtbars);E.global.dtbars=M.copy(G.dtbars)
      E.global.dtbarsSetup=M.copy(G.dtbarsSetup);ElvDB={profiles={Current=E.db}}
      DB=E:GetModule('DTBars2');function DB:RegisterEvent(event,fn)self.eventCallback=fn end
    ''')
    v.execute((ROOT/'ElvUI_DTBars2/options.lua').read_text('utf-8-sig'))
    text = (CORE/'ElvUI/Core/General/PixelPerfect.lua').read_text('utf-8-sig')
    v.execute('''
      function GetScreenWidth()return screenWidth end
      function GetScreenHeight()return screenHeight end
      function E:IsEventRegisteredForObject()return false end
      function SetScreen(width,height,physicalWidth,physicalHeight,eyefinity)
       screenWidth,screenHeight=width,height
       E.physicalWidth,E.physicalHeight=physicalWidth,physicalHeight
       E.global.general.eyefinity=eyefinity
       E:UIScale()
       assert(E.screenwidth==nil and E.screenheight==nil)
      end
    ''')
    v.execute('local E=_G.E;local UIParent=UIParent\n'+
              between(text,'function E:IsEyefinity(', '\nfunction E:UIMult()')+
              between(text,'function E:UIScale()', '\nfunction E:PixelBestSize()'))
    v.execute('''
      SetScreen(1920,1080,1920,1080,false)
      DB:Initialize();EP=LibStub('LibElvUIPlugin-1.0')
      assert(EP.plugins.ElvUI_DTBars2.callback==DB.GetOptions)
      function OpenOptions()
       optionsLoaded=true;EP:OptionsLoaded('ADDON_LOADED','ElvUI_Options')
       A=E.Options.args.dtbars.args
       LibStub('AceConfigRegistry-3.0-ElvUI'):ValidateOptionsTable(E.Options,'ElvUI')
      end
    ''')
    return v


class OptionsCompatibility(unittest.TestCase):
    def test_native_options_event_builds_empty_and_existing_panels(self):
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                v=options_host(rt)
                v.execute('''
                  assert(not E.Options.args.dtbars);OpenOptions()
                  assert(A.width.max==1920 and A.height.max==1080)
                  assert(A.x.min==-1920 and A.x.max==1920)
                  assert(A.y.min==-1080 and A.y.max==1080)
                  DB:InsertPanel('First',3,'HORIZONTAL',300,false,'CENTER','CENTER',0,0,'LOW',false,true)
                  DB:InsertPanel('Second',2,'VERTICAL',150,true,'TOP','TOP',5,-20,'HIGH',false,true)
                  OpenOptions()
                  for _,name in ipairs({'First','Second'})do
                   local a=A[name].args
                   assert(a.width.max==1920 and a.height.max==1080)
                   assert(a.x.min==-1920 and a.x.max==1920)
                   assert(a.y.min==-1080 and a.y.max==1080)
                  end
                ''')

    def test_native_resolution_scale_and_eyefinity_rebuild_preserve_saved_settings(self):
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                v=options_host(rt)
                v.execute('''
                  DB:InsertPanel('Existing',2,'HORIZONTAL',300,false,'CENTER','CENTER',7,-9,'LOW',false,true)
                  E.db.dtbars.Existing.width=333;E.global.dtbarsSetup.x=23
                  local profile,global=M.copy(E.db.dtbars),M.copy(E.global.dtbars)
                  local setup=M.copy(E.global.dtbarsSetup)
                  for _,screen in ipairs({{1280,720,1920,1080,false},{3840,720,5760,1080,true},{2560,1440,2560,1440,false}})do
                   SetScreen(unpack(screen));OpenOptions()
                   local limit=E.eyefinity or screen[1]
                   for _,a in ipairs({A,A.Existing.args})do
                    assert(a.width.max==screen[1]and a.height.max==screen[2])
                    assert(a.x.min==-limit and a.x.max==limit)
                    assert(a.y.min==-screen[2]and a.y.max==screen[2])
                   end
                   assert(M.equal(profile,E.db.dtbars)and M.equal(global,E.global.dtbars))
                   assert(M.equal(setup,E.global.dtbarsSetup))
                  end
                ''')

    def test_real_options_callbacks_keep_panel_profile_and_confirmation_routes(self):
        for rt in [Lua51, LuaJIT]:
            with self.subTest(engine=rt):
                v=options_host(rt)
                v.execute('''
                  DB:InsertPanel('Existing',3,'HORIZONTAL',300,false,'CENTER','CENTER',0,0,'LOW',false,true)
                  OpenOptions();local a=A.Existing.args;local frame=DT.PanelPool.InUse.Existing
                  a.width.set(nil,444);a.height.set(nil,28)
                  assert(a.width.get()==444 and a.height.get()==28)
                  assert(frame:GetWidth()==444 and frame:GetHeight()==28)
                  assert(E.global.dtbarsSetup.width==300)
                  A.advanced.set(nil,true);assert(not a.x.hidden())
                  a.x.set(nil,17);a.y.set(nil,-13)
                  assert(a.x.get()==17 and a.y.get()==-13 and E.lastPopup=='GLOBAL_RL')
                  A.x.set(nil,31);assert(E.global.dtbarsSetup.x==31 and a.x.get()==17)
                  a.slots.set(nil,2);assert(E.lastPopup=='DT_Slot_Changed')
                  E.PopupDialogs.DT_Slot_Changed.OnCancel();assert(a.slots.get()==3)
                  a.slots.set(nil,2);E.PopupDialogs.DT_Slot_Changed.OnAccept()
                  assert(a.slots.get()==2)
                  a.enable.set(nil,false);assert(not frame:IsShown())
                  a.enable.set(nil,true);assert(a.enable.get()and frame.drivers.visibility=='show')
                  A.name.set(nil,'Created');A.create.func();assert(E.lastPopup=='DT_Panel_Add')
                  E.PopupDialogs.DT_Panel_Add.OnAccept();assert(E.global.dtbars.Created and reloaded)
                  a.delete.func();assert(E.lastPopup=='DT_Panel_Delete')
                  E.PopupDialogs.DT_Panel_Delete.OnAccept()
                  assert(not E.global.dtbars.Existing and not E.db.dtbars.Existing)
                ''')


if __name__=='__main__':unittest.main()
