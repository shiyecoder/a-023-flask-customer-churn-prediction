-- ============================================================
-- 车企客户流失预测系统 数据库初始化脚本
-- ============================================================

SET NAMES utf8mb4;
SET CHARACTER SET utf8mb4;

CREATE DATABASE IF NOT EXISTS car_churn DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
USE car_churn;

-- -----------------------------------------------------------
-- 1. 用户表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS users;
CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
  password_hash VARCHAR(255) NOT NULL COMMENT '加密密码',
  nickname VARCHAR(50) DEFAULT '' COMMENT '昵称',
  avatar VARCHAR(255) DEFAULT '' COMMENT '头像路径',
  email VARCHAR(100) DEFAULT '' COMMENT '邮箱',
  phone VARCHAR(20) DEFAULT '' COMMENT '手机号',
  role_id INT DEFAULT 2 COMMENT '角色ID',
  status TINYINT DEFAULT 1 COMMENT '状态 0禁用 1正常',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT='用户表';

-- -----------------------------------------------------------
-- 2. 角色表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS roles;
CREATE TABLE roles (
  id INT AUTO_INCREMENT PRIMARY KEY,
  role_name VARCHAR(50) NOT NULL UNIQUE COMMENT '角色名称',
  role_key VARCHAR(50) NOT NULL UNIQUE COMMENT '角色标识',
  description VARCHAR(200) DEFAULT '' COMMENT '角色描述',
  status TINYINT DEFAULT 1 COMMENT '状态 0禁用 1正常',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT='角色表';

-- -----------------------------------------------------------
-- 3. 菜单表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS menus;
CREATE TABLE menus (
  id INT AUTO_INCREMENT PRIMARY KEY,
  parent_id INT DEFAULT 0 COMMENT '父菜单ID，0为顶级',
  menu_name VARCHAR(50) NOT NULL COMMENT '菜单名称',
  path VARCHAR(200) DEFAULT '' COMMENT '路由路径',
  component VARCHAR(200) DEFAULT '' COMMENT '组件路径',
  icon VARCHAR(100) DEFAULT '' COMMENT '图标',
  sort_order INT DEFAULT 0 COMMENT '排序',
  visible TINYINT DEFAULT 1 COMMENT '是否可见 0隐藏 1显示',
  status TINYINT DEFAULT 1 COMMENT '状态 0禁用 1正常',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT='菜单表';

-- -----------------------------------------------------------
-- 4. 角色-菜单关联表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS role_menus;
CREATE TABLE role_menus (
  id INT AUTO_INCREMENT PRIMARY KEY,
  role_id INT NOT NULL COMMENT '角色ID',
  menu_id INT NOT NULL COMMENT '菜单ID',
  UNIQUE KEY uk_role_menu (role_id, menu_id)
) COMMENT='角色菜单关联表';

-- -----------------------------------------------------------
-- 5. 数据集记录表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS datasets;
CREATE TABLE datasets (
  id INT AUTO_INCREMENT PRIMARY KEY,
  filename VARCHAR(255) NOT NULL COMMENT '文件名',
  file_path VARCHAR(500) DEFAULT '' COMMENT '文件存储路径',
  row_count INT DEFAULT 0 COMMENT '数据行数',
  column_count INT DEFAULT 0 COMMENT '数据列数',
  is_preprocessed TINYINT DEFAULT 0 COMMENT '是否已预处理 0否 1是',
  upload_user_id INT DEFAULT NULL COMMENT '上传用户ID',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT='数据集记录表';

-- -----------------------------------------------------------
-- 6. 客户数据表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
  id INT AUTO_INCREMENT PRIMARY KEY,
  dataset_id INT DEFAULT 1 COMMENT '所属数据集ID',
  data_year INT COMMENT '数据年份',
  car_model VARCHAR(100) COMMENT '车型名称',
  car_category VARCHAR(50) COMMENT '车辆类别',
  power_type VARCHAR(50) COMMENT '动力类型',
  purchase_channel VARCHAR(50) COMMENT '购车渠道',
  config_level VARCHAR(50) COMMENT '配置等级',
  car_age VARCHAR(10) COMMENT '车龄',
  maintenance_count INT COMMENT '年度保养次数',
  repair_count INT COMMENT '年度维修次数',
  avg_annual_spend INT COMMENT '年均消费金额',
  days_since_last_spend INT COMMENT '距今最后消费天数',
  visit_frequency INT COMMENT '到店频率',
  has_value_added_service VARCHAR(10) COMMENT '购买增值服务',
  points_balance INT COMMENT '积分余额',
  points_usage_status VARCHAR(100) COMMENT '积分使用状态',
  complaint_count INT COMMENT '投诉次数',
  complaint_type VARCHAR(50) COMMENT '主要投诉类型',
  satisfaction_score INT COMMENT '满意度',
  joined_marketing VARCHAR(10) COMMENT '参与营销活动',
  monthly_service_contacts INT COMMENT '客服月均联系次数',
  churn_risk_level VARCHAR(10) DEFAULT '' COMMENT '流失风险等级',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT='客户数据表';

-- -----------------------------------------------------------
-- 7. 模型记录表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS models;
CREATE TABLE models (
  id INT AUTO_INCREMENT PRIMARY KEY,
  model_name VARCHAR(100) NOT NULL COMMENT '模型名称',
  model_file_path VARCHAR(255) DEFAULT '' COMMENT '模型文件路径',
  accuracy FLOAT DEFAULT 0 COMMENT '准确率',
  precision_score FLOAT DEFAULT 0 COMMENT '精确率',
  recall_score FLOAT DEFAULT 0 COMMENT '召回率',
  f1_score FLOAT DEFAULT 0 COMMENT 'F1分数',
  auc_score FLOAT DEFAULT 0 COMMENT 'AUC值',
  is_active TINYINT DEFAULT 0 COMMENT '是否当前使用',
  dataset_id INT DEFAULT NULL COMMENT '训练数据集ID',
  train_params TEXT DEFAULT NULL COMMENT '训练参数JSON',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT='模型记录表';

-- -----------------------------------------------------------
-- 8. 预测记录表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS predictions;
CREATE TABLE predictions (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT COMMENT '操作用户ID',
  model_id INT COMMENT '使用的模型ID',
  input_data TEXT COMMENT '输入客户特征JSON',
  risk_level VARCHAR(10) COMMENT '预测结果',
  risk_probability FLOAT COMMENT '预测概率',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT='预测记录表';

-- -----------------------------------------------------------
-- 9. 营销推荐记录表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS marketing_recommendations;
CREATE TABLE marketing_recommendations (
  id INT AUTO_INCREMENT PRIMARY KEY,
  customer_id INT COMMENT '客户ID',
  risk_level VARCHAR(10) COMMENT '风险等级',
  recommend_content TEXT COMMENT '推荐营销方案',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT='营销推荐记录表';

-- -----------------------------------------------------------
-- 10. 登录日志表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS login_logs;
CREATE TABLE login_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT COMMENT '用户ID',
  username VARCHAR(50) COMMENT '用户名',
  ip_address VARCHAR(50) DEFAULT '' COMMENT '登录IP',
  action VARCHAR(10) DEFAULT 'login' COMMENT 'login/logout',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT='登录日志表';

-- -----------------------------------------------------------
-- 11. 操作日志表
-- -----------------------------------------------------------
DROP TABLE IF EXISTS operation_logs;
CREATE TABLE operation_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT COMMENT '操作用户ID',
  username VARCHAR(50) COMMENT '用户名',
  action VARCHAR(100) COMMENT '操作类型',
  detail VARCHAR(500) DEFAULT '' COMMENT '操作描述',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) COMMENT='操作日志表';


-- ============================================================
-- 初始数据
-- ============================================================

-- 角色
INSERT INTO roles (id, role_name, role_key, description, created_at) VALUES
(1, '管理员', 'admin', '系统管理员，拥有所有权限', '2025-09-01 09:00:00'),
(2, '普通用户', 'user', '普通用户，拥有基本操作权限', '2025-09-01 09:00:00');

-- 菜单（visible=0 的在菜单管理和分配菜单中隐藏）
INSERT INTO menus (id, parent_id, menu_name, path, component, icon, sort_order, visible) VALUES
-- 首页
(1, 0, '首页', '/dashboard', 'views/Dashboard.vue', 'Odometer', 1, 1),
-- 数据管理
(2, 0, '数据管理', '', '', 'Folder', 2, 1),
(3, 2, '客户数据', '/data/list', 'views/data/DataList.vue', 'List', 1, 1),
(4, 2, '数据上传', '/data/upload', 'views/data/DataUpload.vue', 'Upload', 2, 1),
(5, 2, '数据预处理', '/data/preprocess', 'views/data/DataPreprocess.vue', 'Setting', 3, 1),
-- 数据分析
(6, 0, '数据分析', '', '', 'TrendCharts', 3, 1),
(7, 6, '客户分布分析', '/analysis/distribution', 'views/analysis/Distribution.vue', 'PieChart', 1, 1),
(8, 6, '消费行为分析', '/analysis/consumption', 'views/analysis/Consumption.vue', 'Coin', 2, 1),
(9, 6, '满意度投诉分析', '/analysis/satisfaction', 'views/analysis/Satisfaction.vue', 'ChatDotSquare', 3, 1),
(10, 6, '特征相关性', '/analysis/correlation', 'views/analysis/Correlation.vue', 'Connection', 4, 1),
-- 模型管理
(11, 0, '模型管理', '', '', 'Cpu', 4, 1),
(12, 11, '模型训练', '/model/train', 'views/model/ModelTrain.vue', 'VideoPlay', 1, 1),
(13, 11, '模型评估', '/model/evaluate', 'views/model/ModelEvaluate.vue', 'DataAnalysis', 2, 1),
(14, 11, '模型对比', '/model/compare', 'views/model/ModelCompare.vue', 'ScaleToOriginal', 3, 1),
-- 流失预测
(15, 0, '流失预测', '/predict/single', 'views/predict/PredictSingle.vue', 'Aim', 5, 1),
-- 风险管理
(16, 0, '风险管理', '', '', 'WarningFilled', 6, 1),
(17, 16, '风险等级总览', '/risk/overview', 'views/risk/RiskOverview.vue', 'DataLine', 1, 1),
(18, 16, '高风险客户', '/risk/high-risk', 'views/risk/HighRisk.vue', 'Warning', 2, 1),
-- 营销推荐
(19, 0, '精准营销', '/marketing/recommend', 'views/marketing/Recommend.vue', 'Promotion', 7, 1),
-- 系统管理
(20, 0, '系统管理', '', '', 'Tools', 8, 1),
(21, 20, '用户管理', '/admin/users', 'views/admin/UserManage.vue', 'User', 1, 1),
(22, 20, '角色管理', '/admin/roles', 'views/admin/RoleManage.vue', 'Avatar', 2, 1),
(23, 20, '菜单管理', '/admin/menus', 'views/admin/MenuManage.vue', 'Menu', 3, 0),
(24, 20, '登录日志', '/admin/login-logs', 'views/admin/LoginLogs.vue', 'Tickets', 4, 1),
(25, 20, '操作日志', '/admin/operation-logs', 'views/admin/OperationLogs.vue', 'Document', 5, 1),
-- 大屏
(26, 0, '数据大屏', '', '', 'Monitor', 9, 1),
(27, 26, '客户概览大屏', '/screen/customer', 'views/screen/CustomerScreen.vue', 'Monitor', 1, 1),
(28, 26, '风险分析大屏', '/screen/risk', 'views/screen/RiskScreen.vue', 'Monitor', 2, 1),
(29, 26, '经营分析大屏', '/screen/business', 'views/screen/BusinessScreen.vue', 'Monitor', 3, 1);

-- 管理员拥有所有菜单
INSERT INTO role_menus (role_id, menu_id) VALUES
(1,1),(1,2),(1,3),(1,4),(1,5),(1,6),(1,7),(1,8),(1,9),(1,10),
(1,11),(1,12),(1,13),(1,14),(1,15),(1,16),(1,17),(1,18),(1,19),(1,20),
(1,21),(1,22),(1,23),(1,24),(1,25),(1,26),(1,27),(1,28),(1,29);

-- 普通用户拥有部分菜单（去掉系统管理）
INSERT INTO role_menus (role_id, menu_id) VALUES
(2,1),(2,2),(2,3),(2,4),(2,5),(2,6),(2,7),(2,8),(2,9),(2,10),
(2,11),(2,12),(2,13),(2,14),(2,15),(2,16),(2,17),(2,18),(2,19),
(2,26),(2,27),(2,28),(2,29);

-- 默认管理员用户 密码: admin123 (bcrypt hash)
INSERT INTO users (id, username, password_hash, nickname, role_id, status, created_at) VALUES
(1, 'admin', 'pbkdf2:sha256:600000$XsZqK9Bv$a0f3e5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4', '系统管理员', 1, 1, '2025-09-01 09:00:00'),
(2, 'user1', 'pbkdf2:sha256:600000$XsZqK9Bv$a0f3e5b6c7d8e9f0a1b2c3d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4', '测试用户', 2, 1, '2025-10-15 14:30:00');

-- 登录日志测试数据
INSERT INTO login_logs (user_id, username, ip_address, action, created_at) VALUES
(1, 'admin', '192.168.1.100', 'login', '2026-01-05 08:30:00'),
(1, 'admin', '192.168.1.100', 'logout', '2026-01-05 12:00:00'),
(2, 'user1', '192.168.1.101', 'login', '2026-01-06 09:15:00'),
(1, 'admin', '192.168.1.100', 'login', '2026-01-10 08:45:00'),
(2, 'user1', '192.168.1.101', 'login', '2026-01-15 10:00:00'),
(1, 'admin', '192.168.1.100', 'login', '2026-02-01 08:30:00'),
(2, 'user1', '192.168.1.102', 'login', '2026-02-10 14:20:00'),
(1, 'admin', '192.168.1.100', 'login', '2026-02-20 09:00:00'),
(1, 'admin', '192.168.1.100', 'logout', '2026-02-20 18:00:00'),
(2, 'user1', '192.168.1.101', 'login', '2026-03-01 08:00:00'),
(1, 'admin', '192.168.1.100', 'login', '2026-03-10 08:30:00'),
(1, 'admin', '192.168.1.100', 'login', '2026-03-15 09:00:00');

-- 操作日志测试数据
INSERT INTO operation_logs (user_id, username, action, detail, created_at) VALUES
(1, 'admin', '上传数据', '上传数据集 BlueRay..v3.csv，共15000条记录', '2026-01-05 09:00:00'),
(1, 'admin', '数据预处理', '对数据集进行预处理，构建流失标签', '2026-01-05 09:30:00'),
(1, 'admin', '模型训练', '训练随机森林模型', '2026-01-06 10:00:00'),
(1, 'admin', '模型训练', '训练XGBoost模型', '2026-01-06 10:30:00'),
(2, 'user1', '流失预测', '对单个客户进行流失预测', '2026-01-10 14:00:00'),
(1, 'admin', '模型训练', '训练LightGBM模型', '2026-01-20 09:00:00'),
(2, 'user1', '流失预测', '对单个客户进行流失预测', '2026-02-05 11:00:00'),
(1, 'admin', '用户管理', '新增用户 user2', '2026-02-15 10:00:00'),
(1, 'admin', '模型训练', '训练DNN深度神经网络模型', '2026-03-01 09:00:00'),
(2, 'user1', '营销推荐', '查看客户营销推荐方案', '2026-03-10 15:00:00');

-- 预测记录测试数据
INSERT INTO predictions (user_id, model_id, input_data, risk_level, risk_probability, created_at) VALUES
(2, 1, '{"car_category":"SUV","power_type":"纯电 (BEV)","satisfaction_score":4}', '高风险', 0.85, '2026-01-10 14:00:00'),
(2, 1, '{"car_category":"MPV","power_type":"插混 (PHEV)","satisfaction_score":8}', '低风险', 0.15, '2026-02-05 11:00:00'),
(1, 1, '{"car_category":"轿车","power_type":"燃油 (ICE)","satisfaction_score":6}', '中风险', 0.55, '2026-02-20 16:00:00'),
(2, 1, '{"car_category":"SUV","power_type":"增程 (REEV)","satisfaction_score":3}', '高风险', 0.92, '2026-03-05 10:00:00'),
(1, 1, '{"car_category":"跑车/性能车","power_type":"燃油 (ICE)","satisfaction_score":9}', '低风险', 0.08, '2026-03-12 14:30:00');

-- 营销推荐测试数据
INSERT INTO marketing_recommendations (customer_id, risk_level, recommend_content, created_at) VALUES
(100, '高风险', '专属优惠券 + 1v1客服回访 + 免费保养券', '2026-01-15 10:00:00'),
(200, '中风险', '节日关怀短信 + 到店礼品 + 增值服务体验', '2026-02-01 11:00:00'),
(300, '低风险', '常规会员活动推送 + 新车试驾邀约', '2026-02-20 14:00:00'),
(150, '高风险', '专属优惠券 + 客服回访 + 积分翻倍活动', '2026-03-01 09:30:00'),
(250, '中风险', '节日关怀 + 到店礼品 + 增值服务体验', '2026-03-10 16:00:00');
