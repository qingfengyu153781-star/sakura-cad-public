# sakura-intake

先取得原始平面、方向、单位和尺寸来源。新项目用 sakura_cad(action=init,output=sample) 创建 sample/project.json，复制编辑，不能拿样例冒充实测。根 version=1、units=mm、title、wall_mm、rooms。房间 id 全局唯一，name，box=[西,南,东,北] 为世界坐标内净面，height，floor、ceiling，lights=[[局部x,y,直径]]，views={N:E-601}（实际 JSON 须加引号），items 和 openings 可为空数组。只支持正交矩形房间，斜墙、曲墙、梁柱或变墙厚先列不适用，不可强制拟合。
洞口 kind=window/slide/swing/passage，wall=N/E/S/W，u=[左,右]按面对该墙的观察者从左量，z=[底,顶]。平开门另有 hinge=left/right 和 swing=in/out。共墙两侧填写相同 pair，镜像左右及内外，净面相隔一墙厚。未知竖向数据先列缺，不用默认值假装测量。check 后按 report.json 定位。
