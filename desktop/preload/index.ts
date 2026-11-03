// Built explicitly but never loaded by the windowless closed-startup main.
// No contextBridge/ipcRenderer/credential receiver is exposed in this profile.
throw new Error("closed-startup/1 has no preload runtime");
export {};
