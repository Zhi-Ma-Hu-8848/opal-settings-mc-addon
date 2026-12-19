# -*- coding: utf-8 -*-
from mod.common.mod import Mod


@Mod.Binding(name='opal', version='1.0.0')
class Opal(object):
    @Mod.InitClient()
    def start(self):
        import mod.client.extraClientApi as api
        api.RegisterSystem('opal', 'client', 'opal.client.Settings')
