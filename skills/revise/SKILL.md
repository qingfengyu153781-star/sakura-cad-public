# sakura-revise

工具动作 revise：project 是修改后的 JSON，prior 是先前 publish 或 revise 输出目录（含 source、sheets、native.json、report.json），allow 是授权图号英文逗号串，output 必须是未使用的新目录。不要把已撤页补回。先按用户授权范围运行。检查 report.json 的 revision.changed/frozen 和 FROZEN_CHANGE，未授权时不得扩大范围重跑。源图比较 TABLES、BLOCKS、ENTITIES，含绘制顺序，不比较全部头部变量、字典和外部资源。只有图号与顺序未变的本引擎新项目支持局部修订，不支持复现样板。原生输出文件按旧发布记录校验哈希，冻结页复制四格式。保持旧版只读。

用户已认可部分必须冻结。记录原图号、文件哈希和每次改动前后截图。复制 JSON 后按 id 修改，重新 check 和 preview 到新目录，比较整套而非仅目标页。变更投影、开口或层板时同时看结构/家具/地面/顶棚和相邻房间立面；检查撤页引用。只换材料时先确认不改变柜体和墙体端点。若非目标页有差异，先找出参数依赖，不能覆盖原稿。
未确认的安装数据不改作实测，人工记录可接受范围和不适用条件。
