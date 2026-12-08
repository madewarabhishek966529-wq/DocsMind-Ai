const {contextBridge}=require('electron');contextBridge.exposeInMainWorld('documind',{apiBase:'http://127.0.0.1:8765'});
