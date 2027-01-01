# 复核步骤

公开快照对应 1,326 个入口。所有脚本都从仓库根目录调用。无需运行原版程序或测试 DLL。原版文件和本地构建目录请保存在仓库以外，检验完成后不要提交生成的输入和编译产物。

## 1. 只核对登记表

只需 Python 3.10 以上及标准库。保留文件原始换行。

```sh
python3 -B tools/check.py
```

该命令核对 SHA256SUMS、各组源码摘要、去重、完整区间重叠、原样与换算分类、逐项记录与阶段统计。没有原版文件时，模板组的源码还原会明确显示为延后。清单能检出文件变化，不能单独证明原始判断成立。

## 2. 自备原版的区间核对

仅适用于 1.10c 的 x86 映像，SHA-256 为 `804107d9033601f69c251a5e6e449bd88d9add36591129db394765295893bac6`。下文以占位路径表示个人持有的副本。

```sh
python3 -B tools/check.py --original ../reference/th19.exe
```

按 PE 节表解析原版地址，逐项复算 1,326 个正文和完整区间摘要，核对引用字段的原始目标。相关模板所需的诊断字符串和数值参数由 [source.py](../tools/source.py) 从本地参照读入，复原后按原始源码清单核验。涉及 laser、slot_address、wk_aura、wk_dot_bank_resource_pair、wk_dot_bomb_native_cohort、wk_dot_card_draw_chain、wk_dot_card_visual_slot、wk_dot_field_boundary、wk_dot_fog_interpolation、wk_dot_guided_native、wk_dot_laser_contact_native、wk_dot_laser_unified_native、wk_dot_native_stage_retirement、wk_dot_polygon_native、wk_dot_script_asset、wk_dot_six_bomb_native、wk_dot_stage_mesh、wk_dot_trophy_dequeue、wk_dot_trophy_init_erase、wk_dot_trophy_registered_draw、wk_dot_tsukasa_native、wk_format_ucrt、wk_laser_area、wk_options。对其他扩展组，编译阶段不需要原版。

## 3. 从 C++ 编译扩展组

使用 Visual Studio 的 x86 Native Tools 命令提示符。复验版本为 cl、c1xx、c2 19.40.33821.0，link 14.40.33821.0。使用对应的 MSVC 头文件和 Windows SDK UCRT 头文件。脚本不安装编译器或修改工具链。不同版本可能改变指令、符号和边界。

```bat
python -B tools/build.py fields ..\out\fields
python -B tools/build.py wk_aura ..\out\aura --original ..\reference\th19.exe
python -B tools/build.py fields ..\out\fields-primary --kind primary
```

每次选择一个新的输出目录。该目录包含本地源码输入及 A、B 两套产物。默认 ordinary 以相同的战斗单元、服务单元和[随机数调用端](../client/portable.cpp)普通链接，交换对象文件顺序，两次均不传函数排序表。primary 在 B 中按 A 的符号名重排。两个布局分别使用标准 DLL 基址 0x600000 和 0x800000。每个被计入的入口必须改变相对基址的偏移。全部编译和链接选项见 [build.py](../tools/build.py)。

## 4. 核验本地编译产物

将 A、B 子目录保留在同一父目录中。使用 Linux、Python 3.10 以上、pefile 2024.8.26、Capstone 5.0.9 和位于 /usr/bin/llvm-pdbutil 的 LLVM 工具。每个子目录必须包含 group.dll、group.map、group.pdb。

```sh
python3 -B tools/image.py fields ../out/fields --original ../reference/th19.exe
python3 -B tools/image.py wk_aura ../out/aura --original ../reference/th19.exe
python3 -B tools/image.py fields ../out/fields-primary --kind primary
python3 -B tools/controls.py ../out/aura
```

检查器读取 PE、链接映射和配对的 PDB，按实际符号确定入口、下一入口和引用目标，校验调试记录长度、指令解码和重定位。逐处验证候选引用后反算原地址，核对完整区间与指令正文摘要。提供原版时再与实物逐字节比较。脚本只读取编译结果，不会修改产物。原始映像摘要、RVA 或符号不同会导致失败，不能据此认定其他版本编译器生成的程序在行为上一定不同。

controls.py 用 wk_aura 的普通链接结果检查错误长度、符号错配、内存副本单字节改动和调试文件错配，七次错误输入均应被拒绝。

image.py 只重查由本组贡献的登记入口。fields 应返回 43 项，wk_aura 返回 2 项。wk_aura 合编中还有其他组已登记的入口和未通过项，详见[全组明细](../data/contexts.csv)。

## 5. 早期构建与行为试验

[早期源码](../legacy/)包含 pilot、tasks、battle 和独立的四参数声明实验。四组采用[单独的编译命令片段](../legacy/recipes/)，没有接入上面的扩展组构建命令。片段中的路径是隔离环境挂载点。tasks 和 battle 需另备 Microsoft CRT 的 gs_cookie.c、对应运行库对象与系统导入库。battle 的排序表算法与扩展组相同。自行构建后，可用 image.py 加 `--kind primary`，选择 legacy-pilot、legacy-tasks、legacy-battle 或 legacy-quad。早期组存在四个重复入口，汇总时只计一次。

[原验收代码](../audit/)和[各组测试驱动](../reviewer/)用于审查测量口径，部分依赖隔离环境、外部工具链及单独的输入目录。公开工具可以复核表格和静态构建，没有打包本机完整的行为执行环境。重新执行行为、负对照和回滚需要另行准备对应环境，不能用本页命令的成功代替。

## 含静态运行库的组

若组的证明文件包含 `stock`，还需向 `tools/build.py` 传入 `--stock-dir`，指向本机 x86 库及其配套 PDB 所在目录。文件名、各文件的 SHA-256、库的链接顺序和配方摘要见该组的 `proof` 文件。仓库不提供这些微软文件。各源文件的选项和链接顺序见 `tools/build.py`。带有 `build_recipe` 的四单元组不需要附加运行库。

`wk_dot_replay_native` 包含数组成员析构回调。核对该组时请给 `tools/image.py` 传入 `--original`。工具会对照原程序检查数组构造及销毁时传递的回调和对象归属。

复核工具比较完整区间、每个登记的符号引用、调试长度和两种布局。链接器产生的非驻留元数据通过确切的记录数与完整清单摘要单独核对，保留重复项，不能用来登记代码或增加匹配数。实际函数、导入、导出和有效异常处理项仍按原身份核对。公开复核不包含本地 Windows 服务模拟环境。
