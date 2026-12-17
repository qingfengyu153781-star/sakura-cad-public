# Sakura CAD · DSH 室内制图插件（公开版）

> **配合对照图、家具数据库和项目资料库使用，效果更佳。**

对照图用于校核表现，数据库用于匹配家具尺寸和视向，项目资料用于核实洞口、设备和标高。仅选用有权使用的资料，整理为项目输入；本包不会自动联网检索数据库。

含六项内置技能和虚构双室示例。公开版不含真实项目、授权图库或旧工程复现功能。默认使用程序绘制的参数符号。请勿提交私有资料、运行日志和实际输出。

## 快速使用

Windows，Node 20+，Python 3.12，中文字体 SimHei。解压发布附件后在 package 目录或从源码目录运行：

    python -m pip install -r engine/requirements.txt
    python engine/run.py init out-start
    python engine/run.py check out-check --project out-start/project.json
    python engine/run.py preview out-preview --project out-start/project.json

每次选择新目录。查看 report.json、source 内的 DXF 和 review.pdf。输入为毫米，矩形净面，房内以西南角为原点，洞口从面对墙的左边起量。见 [输入技能](skills/intake/SKILL.md) 和 [样例](examples/qingchuan.json)。

## DSH 安装

备份目标 profile。用 dsh plugin --profile desktop add ./local-sakura-cad-public-0.6.0.tgz --ignore-scripts 安装。确认配置 package.json 的 dsh.profile.bundles 中包含 @local/sakura-cad-public 一次；用 dsh --profile desktop --dump-config 检查。不要与同工具名的版本并用。让环境变量 SAKURA_CAD_PYTHON 指向装有上述依赖的 python.exe。重启后调用 sakura_cad 的 help。

动作：init 样例，check 预检，generate DXF，preview 出 PNG 和 PDF，publish 原生出版，revise 按 prior 旧目录和 allow 逗号图号列表做冻结修订。原生功能需合法安装 AutoCAD 并设置 SAKURA_ACCORE 指向 accoreconsole.exe 绝对路径。工具会启动本地程序，请在可信环境使用。

仅供审图校样，非施工发行。不自动识别扫描图、核定工程数据或处理复杂户型。人工复核视向、遮挡、通道、五金、材质、标注、机电开孔和施工条件。
