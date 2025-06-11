-- ----------------------------
-- 老年陪伴服务系统数据库 - 表结构创建脚本（最终稳定版）
-- 说明：修复所有外键类型不匹配，统一使用 BIGINT UNSIGNED
-- 执行顺序：直接执行，已严格按依赖排序
-- ----------------------------

-- 创建/切换数据库
DROP DATABASE IF EXISTS `elderly_care_service`;
CREATE DATABASE IF NOT EXISTS `elderly_care_service` 
CHARACTER SET 'utf8mb4' COLLATE 'utf8mb4_unicode_ci';
USE `elderly_care_service`;

-- ----------------------------
-- 基础字典表（无依赖）
-- ----------------------------

-- 1. 用户角色表
CREATE TABLE IF NOT EXISTS `user_roles` (
  `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '角色ID',
  `role_name` VARCHAR(20) UNIQUE NOT NULL COMMENT '角色名(老人/家属/陪伴者)',
  INDEX `idx_role_name` (`role_name`) COMMENT '角色名索引'
) COMMENT '用户角色字典表';

-- 2. 服务类型表
CREATE TABLE IF NOT EXISTS `service_types` (
  `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '服务类型ID',
  `name` VARCHAR(50) UNIQUE NOT NULL COMMENT '服务名称',
  `description` TEXT COMMENT '服务详细描述',
  INDEX `idx_service_name` (`name`) COMMENT '服务名索引'
) COMMENT '服务类型字典表';

-- 3. 订单状态表
CREATE TABLE IF NOT EXISTS `order_statuses` (
  `id` BIGINT UNSIGNED AUTO_INCREMENT PRIMARY KEY COMMENT '状态ID', -- 原为 BIGINT，现改为 UNSIGNED
  `status` VARCHAR(20) UNIQUE NOT NULL COMMENT '状态值(pending/matched/in_progress/completed)',
  INDEX `idx_status` (`status`) COMMENT '状态值索引'
) COMMENT '订单状态字典表';

-- ----------------------------
-- 用户核心表（依赖基础字典表）
-- ----------------------------

-- 4. 用户主表
CREATE TABLE IF NOT EXISTS `users` (
  `id` CHAR(36) PRIMARY KEY COMMENT '用户唯一标识（UUID）',
  `phone_number` VARCHAR(15) UNIQUE NOT NULL COMMENT '手机号（登录账号）', -- 自动创建唯一索引
  `password_hash` CHAR(64) NOT NULL COMMENT '密码哈希(SHA256)',
  `full_name` VARCHAR(100) NOT NULL COMMENT '用户全名',
  `user_role_id` BIGINT UNSIGNED NOT NULL COMMENT '关联角色ID',
  `created_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  `is_verified` BOOLEAN DEFAULT FALSE COMMENT '实名认证状态',
  FOREIGN KEY (`user_role_id`) REFERENCES `user_roles` (`id`) 
  ON DELETE RESTRICT ON UPDATE CASCADE,
  -- 移除 UNIQUE INDEX `idx_phone_number` (`phone_number`), -- 重复索引
  INDEX `idx_user_role_id` (`user_role_id`)
) COMMENT '用户主表';

-- SHOW WARNINGS;

-- 5. 陪伴者信息表
CREATE TABLE IF NOT EXISTS `companions` (
  `user_id` CHAR(36) PRIMARY KEY COMMENT '陪伴者用户ID（关联 users.id）',
  `certification_id` VARCHAR(50) UNIQUE COMMENT '资质证书编号',
  `service_count` INT DEFAULT 0 COMMENT '累计服务次数',
  `avg_rating` DECIMAL(3,2) DEFAULT 0.00 COMMENT '平均评分(0-5分)',
  FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) 
  ON DELETE CASCADE ON UPDATE CASCADE,
  INDEX `idx_avg_rating` (`avg_rating`)
) COMMENT '陪伴者信息表';

-- 6. 宠物信息表
CREATE TABLE IF NOT EXISTS `pets` (
  `id` CHAR(36) PRIMARY KEY COMMENT '宠物唯一标识（UUID）',
  `owner_id` CHAR(36) NOT NULL COMMENT '主人用户ID（关联 users.id）',
  `name` VARCHAR(50) NOT NULL COMMENT '宠物昵称',
  `pet_type` VARCHAR(20) NOT NULL COMMENT '宠物类型(猫/狗等)',
  `special_notes` TEXT COMMENT '特殊注意事项',
  FOREIGN KEY (`owner_id`) REFERENCES `users` (`id`) 
  ON DELETE CASCADE ON UPDATE CASCADE,
  INDEX `idx_pet_type` (`pet_type`)
) COMMENT '宠物信息表';

-- 7. 设备注册表
CREATE TABLE IF NOT EXISTS `device_registry` (
  `id` CHAR(36) PRIMARY KEY COMMENT '设备唯一标识（UUID）',
  `user_id` CHAR(36) NOT NULL COMMENT '用户ID（关联 users.id）',
  `device_type` VARCHAR(20) NOT NULL COMMENT '设备类型(watch/phone/bracelet)',
  `mac_address` CHAR(17) UNIQUE NOT NULL COMMENT '物理地址（MAC地址）',
  `last_active` TIMESTAMP COMMENT '最后活跃时间',
  FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) 
  ON DELETE CASCADE ON UPDATE CASCADE,
  INDEX `idx_device_type_user` (`device_type`, `user_id`)
) COMMENT '设备注册表';

-- ----------------------------
-- 业务表（依赖用户表和字典表）
-- ----------------------------

-- 8. 服务订单表（关键修正：order_status_id 改为 BIGINT UNSIGNED）
CREATE TABLE IF NOT EXISTS `service_orders` (
  `id` CHAR(36) PRIMARY KEY COMMENT '订单唯一标识（UUID）',
  `customer_id` CHAR(36) NOT NULL COMMENT '客户用户ID（关联 users.id）',
  `companion_id` CHAR(36) COMMENT '陪伴者用户ID（关联 users.id，可选）',
  `service_type_id` BIGINT UNSIGNED NOT NULL COMMENT '服务类型ID（关联 service_types.id）',
  `scheduled_time` TIMESTAMP NOT NULL COMMENT '预约服务时间',
  `duration_minutes` INT NOT NULL COMMENT '服务时长(分钟)',
  `address` VARCHAR(255) NOT NULL COMMENT '服务地址',
  `order_status_id` BIGINT UNSIGNED NOT NULL COMMENT '订单状态ID（关联 order_statuses.id）', -- 改为 UNSIGNED
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '下单时间',
  FOREIGN KEY (`customer_id`) REFERENCES `users` (`id`) 
  ON DELETE RESTRICT ON UPDATE CASCADE,
  FOREIGN KEY (`companion_id`) REFERENCES `users` (`id`) 
  ON DELETE SET NULL ON UPDATE CASCADE,
  FOREIGN KEY (`service_type_id`) REFERENCES `service_types` (`id`) 
  ON DELETE RESTRICT ON UPDATE CASCADE,
  FOREIGN KEY (`order_status_id`) REFERENCES `order_statuses` (`id`) 
  ON DELETE RESTRICT ON UPDATE CASCADE, -- 关联 BIGINT UNSIGNED 主键
  INDEX `idx_customer_status` (`customer_id`, `order_status_id`),
  INDEX `idx_scheduled_time` (`scheduled_time`)
) COMMENT '服务订单表';

-- 9. 实时位置表
CREATE TABLE IF NOT EXISTS `locations` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '位置记录ID',
  `user_id` CHAR(36) NOT NULL COMMENT '用户ID（关联 users.id）',
  `order_id` CHAR(36) COMMENT '订单ID（关联 service_orders.id，可选）',
  `latitude` DECIMAL(9,6) NOT NULL COMMENT '纬度坐标',
  `longitude` DECIMAL(9,6) NOT NULL COMMENT '经度坐标',
  `recorded_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
  FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) 
  ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`order_id`) REFERENCES `service_orders` (`id`) 
  ON DELETE SET NULL ON UPDATE CASCADE,
  INDEX `idx_user_recorded_at` (`user_id`, `recorded_at`),
  INDEX `idx_geo_location` (`latitude`, `longitude`)
) COMMENT '实时位置表';

-- 10. 健康监测表
CREATE TABLE IF NOT EXISTS `health_metrics` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '健康记录ID',
  `user_id` CHAR(36) NOT NULL COMMENT '用户ID（老人，关联 users.id）',
  `device_id` CHAR(36) NOT NULL COMMENT '设备ID（关联 device_registry.id）',
  `heart_rate` INT COMMENT '心率(bpm)',
  `blood_pressure` VARCHAR(10) COMMENT '血压(格式:120/80)',
  `fall_detected` BOOLEAN DEFAULT FALSE COMMENT '跌倒检测标记',
  `recorded_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '记录时间',
  FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) 
  ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`device_id`) REFERENCES `device_registry` (`id`) 
  ON DELETE RESTRICT ON UPDATE CASCADE,
  INDEX `idx_user_recorded_at_health` (`user_id`, `recorded_at`)
) COMMENT '健康监测表';

-- 11. 告警事件表
CREATE TABLE IF NOT EXISTS `alerts` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '告警ID',
  `user_id` CHAR(36) NOT NULL COMMENT '用户ID（关联 users.id）',
  `order_id` CHAR(36) COMMENT '订单ID（关联 service_orders.id，可选）',
  `alert_type` VARCHAR(20) NOT NULL COMMENT '告警类型(health/geo/service)',
  `message` VARCHAR(255) NOT NULL COMMENT '告警内容',
  `severity` SMALLINT DEFAULT 1 COMMENT '严重等级(1-3)',
  `triggered_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '触发时间',
  `resolved_at` TIMESTAMP COMMENT '解决时间',
  FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) 
  ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`order_id`) REFERENCES `service_orders` (`id`) 
  ON DELETE SET NULL ON UPDATE CASCADE,
  INDEX `idx_alert_type_triggered` (`alert_type`, `triggered_at`)
) COMMENT '告警事件表';

-- 12. 服务反馈表
CREATE TABLE IF NOT EXISTS `feedbacks` (
  `id` BIGINT AUTO_INCREMENT PRIMARY KEY COMMENT '反馈ID',
  `order_id` CHAR(36) UNIQUE NOT NULL COMMENT '订单ID（关联 service_orders.id，唯一约束）',
  `rating` SMALLINT CHECK (`rating` BETWEEN 1 AND 5) COMMENT '满意度评分(1-5分)',
  `comment` TEXT COMMENT '文字评价',
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '评价时间',
  FOREIGN KEY (`order_id`) REFERENCES `service_orders` (`id`) 
  ON DELETE CASCADE ON UPDATE CASCADE
) COMMENT '服务反馈表';

-- 13. 陪伴者技能表
CREATE TABLE IF NOT EXISTS `companion_skills` (
  `companion_id` CHAR(36) NOT NULL COMMENT '陪伴者ID（关联 companions.user_id）',
  `service_type_id` BIGINT UNSIGNED NOT NULL COMMENT '服务类型ID（关联 service_types.id）',
  `proficiency_level` SMALLINT DEFAULT 1 COMMENT '技能熟练度(1-5级)',
  PRIMARY KEY (`companion_id`, `service_type_id`),
  FOREIGN KEY (`companion_id`) REFERENCES `companions` (`user_id`) 
  ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (`service_type_id`) REFERENCES `service_types` (`id`) 
  ON DELETE RESTRICT ON UPDATE CASCADE,
  INDEX `idx_proficiency_level` (`proficiency_level`)
) COMMENT '陪伴者技能表';
