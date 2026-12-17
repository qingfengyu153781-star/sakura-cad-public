# sakura-draw

调用 generate 输出 source 内可编辑 DXF；preview 另生成分图和 review.pdf。图号 E-101..104 依次为结构、家具、地面、顶棚，立面按 views，默认目标4+8，不用大样凑数。无轴号圈及贯穿轴线，E-102 只有图签保留图号。SHEET 实际尺寸，A3 纸面毫米。
以视向投影：N=x、E=房深−y、S=房宽−x、W=y。指定 cuts 为从目标墙向房内的观察距离；默认68%仅为试排，按中心筛选有跨切面误差。检查 report.sheets.items 的 behind/front/back/side，墙挂在后、家具在前，腿间保留透空。新图当前为参数符号，不代表实物同款。
