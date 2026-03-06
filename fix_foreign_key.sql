-- 修复外键约束脚本

USE traffic_analysis;

-- 1. 删除旧的外键约束
ALTER TABLE accidents DROP FOREIGN KEY accidents_ibfk_1;

-- 2. 添加新的外键约束（支持级联删除）
ALTER TABLE accidents 
ADD CONSTRAINT fk_cluster 
FOREIGN KEY (cluster_id) REFERENCES clusters(id) 
ON DELETE SET NULL
ON UPDATE CASCADE;

-- 完成
SELECT '外键约束已更新' AS status;

