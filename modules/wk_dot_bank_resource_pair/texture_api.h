enum class GraphicsFormat : unsigned { unknown=0, argb8=21 };
using MakeTexture=long (__stdcall *)(RenderDevice*,unsigned,unsigned,unsigned,unsigned,GraphicsFormat,unsigned,Texture**);
extern "C" {
extern MakeTexture d3dx_create_texture;
extern const GraphicsFormat animation_d3d_format[9];
extern const unsigned animation_format_size[9];
}
