#pragma once
struct DisplayConfig {unsigned options;unsigned other[4];int minWidth,minHeight;int windowWidth,windowHeight,monitorWidth,monitorHeight,width,height;float scale;};
struct DisplayMode {int width,height;};
struct PlayfieldLayout {
 unsigned initial[4];int logicalWidth,logicalHeight,playWidth,playHeight;
 int horizontalMargin,verticalMargin,sideLeft,sideRight,leftClip,leftClip2,sideCenter[2],sideTop[2];
 int scaledLeft,scaledRight,scaledInset,scaledInset2,middle1,centeredPlayY,middle2,scaledInset3;
 char intervening[0x208c-0x68]; DisplayConfig settings;
 __declspec(dllexport) void update_playfield_targets(int update);
};

extern "C" {extern PlayfieldLayout frontend;extern unsigned char stageResolutionClass;}
static_assert(__builtin_offsetof(PlayfieldLayout,settings)==0x208c && __builtin_offsetof(PlayfieldLayout,sideCenter)==0x38);