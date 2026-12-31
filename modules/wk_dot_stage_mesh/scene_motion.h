struct SceneMotion {u8 prefix[0x14];int cursor;u8 pad[0x224-0x18];View stageCamera;u8 toObjects[4];Object layers[8];
 __declspec(dllexport) void stepScript();__declspec(dllexport) void stepTracks();};