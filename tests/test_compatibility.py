import unittest
from bootstrap import ROOT,CORE,load,Lua51,LuaJIT,between
class NativePanels(unittest.TestCase):
 def test_actual_plugin_keeps_native_pool_and_per_profile_views(self):
  for engine in [Lua51,LuaJIT]:
   with self.subTest(engine=engine):
    v=load(engine);v.execute("""
     E.PopupDialogs={};function E:UpdateAll()end
     function IsInInstance()return false,'none'end
     function ReloadUI()reloaded=true end
     LibStub=function()return{RegisterPlugin=function()end}end
     NativeRegister,NativePoints,NativeSettings=DT.RegisterPanel,DT.GetDataPanelPoint,DT.GetPanelSettings
     ElvDB={profiles={Current=E.db}}
    """)
    core=(CORE/'ElvUI/Core/Modules/DataTexts/DataTexts.lua').read_text('utf-8-sig')
    v.execute('local E,DT,LSM=_G.E,_G.DT,_G.E.Libs.LSM;local pairs=pairs;local IsInInstance=IsInInstance\n'+between(core,'function DT:LoadDataTexts(', '\nfunction DT:PanelSizeChanged('))
    v.execute((ROOT/'ElvUI_DTBars2/core.lua').read_text('utf-8-sig'),'ElvUI_DTBars2',v.table())
    v.execute("""
     E.db.dtbars={};E.global.dtbars={};E.global.dtbarsSetup={height=23}
     DB=E.moduleMap.DTBars2
     assert(DT.RegisterPanel==NativeRegister and DT.GetDataPanelPoint==NativePoints and DT.GetPanelSettings==NativeSettings)
     for n=1,5 do
      local name='DTB2_Test'..n;DB:InsertPanel(name,n,'VERTICAL',180,true,'CENTER','CENTER',0,0,'HIGH',false,false)
      E.db.dtbars[name].height=23;E.db.dtbars[name].combatHide=true;E.db.dtbars[name].vehicleHide=true;DB:Update()
      local panel=DT.PanelPool.InUse[name];assert(#panel.dataPanels==n and panel:GetHeight()==23*n and panel:GetWidth()==180)
      assert(panel.drivers.visibility=='[combat] hide; [vehicleui] hide; show')
      E.db.movers[panel.moverName]='CUSTOM';E.db.dtbars[name].enable=false;DB:Update()
      assert(not panel:IsShown()and E.db.movers[panel.moverName]=='CUSTOM')
      E.db.dtbars[name]={enable=true,width=299,height=27,growth='HORIZONTAL'};DB:Update()
      assert(DT.PanelPool.InUse[name]==panel and panel:GetWidth()==299 and panel:GetHeight()==27)
      assert(E.global.datatexts.customPanels[name].height~=27)
     end
     local panel=DT.PanelPool.InUse.DTB2_Test5;DB:DeletePanel('DTB2_Test5')
     assert(not E.global.datatexts.customPanels.DTB2_Test5 and not DT.PanelPool.InUse.DTB2_Test5 and DT.PanelPool.Free.DTB2_Test5==panel)
    """)
if __name__=='__main__':unittest.main()
