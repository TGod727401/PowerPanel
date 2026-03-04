# API设计文档

## 一、用户服务 (UserService)

### 1.1 登录验证
```python
UserService.login(username: str, password: str) -> dict
```
- 参数：`username` 账号, `password` 密码
- 返回：`{'success': bool, 'message': str, 'user': dict}`

### 1.2 获取用户列表
```python
UserService.get_all_users(page: int, page_size: int) -> dict
```
- 参数：`page` 页码, `page_size` 每页数量
- 返回：`{'total': int, 'users': list}`

### 1.3 创建用户
```python
UserService.create_user(data: dict) -> dict
```
- 参数：`data` 包含 username, password, real_name, phone, role_id 等
- 返回：`{'success': bool, 'message': str, 'user_id': int}`

### 1.4 更新用户
```python
UserService.update_user(user_id: int, data: dict) -> dict
```
- 参数：`user_id` 用户ID, `data` 更新数据
- 返回：`{'success': bool, 'message': str}`

### 1.5 删除用户
```python
UserService.delete_user(user_id: int, current_user_id: int) -> dict
```
- 返回：`{'success': bool, 'message': str}`

### 1.6 修改用户状态
```python
UserService.change_user_status(user_id: int, status: int, current_user_id: int) -> dict
```
- 参数：`status` 0正常 1封号
- 返回：`{'success': bool, 'message': str}`

---

## 二、角色服务 (RoleService)

### 2.1 获取所有角色
```python
RoleService.get_all_roles() -> list
```
- 返回：角色列表

### 2.2 创建角色
```python
RoleService.create_role(data: dict) -> dict
```
- 参数：`data` 包含 name, description, permissions
- 返回：`{'success': bool, 'role_id': int}`

### 2.3 更新角色
```python
RoleService.update_role(role_id: int, data: dict) -> dict
```
- 返回：`{'success': bool, 'message': str}`

### 2.4 删除角色
```python
RoleService.delete_role(role_id: int) -> dict
```
- 返回：`{'success': bool, 'message': str}`

---

## 三、告警服务 (AlarmService)

### 3.1 获取告警列表
```python
AlarmService.get_alarms(page: int, page_size: int, filters: dict) -> dict
```
- 参数：`filters` 筛选条件
- 返回：`{'total': int, 'alarms': list}`

### 3.2 获取告警详情
```python
AlarmService.get_alarm_by_id(alarm_id: int) -> dict
```

### 3.3 确认告警
```python
AlarmService.confirm_alarm(alarm_id: int, user_id: int) -> dict
```

### 3.4 处理告警
```python
AlarmService.process_alarm(alarm_id: int, user_id: int, content: str) -> dict
```

### 3.5 关闭告警
```python
AlarmService.close_alarm(alarm_id: int, user_id: int) -> dict
```

### 3.6 获取告警统计
```python
AlarmService.get_alarm_statistics(days: int) -> dict
```

### 3.7 创建告警
```python
AlarmService.create_alarm(data: dict) -> dict
```

---

## 四、工单服务 (WorkOrderService)

### 4.1 获取工单列表
```python
WorkOrderService.get_work_orders(page: int, page_size: int, filters: dict) -> dict
```

### 4.2 创建工单
```python
WorkOrderService.create_work_order(data: dict) -> dict
```

### 4.3 分配工单
```python
WorkOrderService.assign_work_order(order_id: int, user_id: int, assigned_user_id: int) -> dict
```

### 4.4 处理工单
```python
WorkOrderService.handle_work_order(order_id: int, user_id: int, content: str) -> dict
```

### 4.5 完成工单
```python
WorkOrderService.complete_work_order(order_id: int, user_id: int) -> dict
```

### 4.6 关闭工单
```python
WorkOrderService.close_work_order(order_id: int, user_id: int) -> dict
```

---

## 五、策略服务 (StrategyService)

### 5.1 获取策略列表
```python
StrategyService.get_strategies(page: int, page_size: int, filters: dict) -> dict
```

### 5.2 创建策略
```python
StrategyService.create_strategy(data: dict) -> dict
```

### 5.3 更新策略
```python
StrategyService.update_strategy(strategy_id: int, data: dict) -> dict
```

### 5.4 删除策略
```python
StrategyService.delete_strategy(strategy_id: int) -> dict
```

---

## 六、电价配置服务 (PriceConfigService)

### 6.1 获取电价配置
```python
PriceConfigService.get_configs(page: int, page_size: int) -> dict
```

### 6.2 创建电价配置
```python
PriceConfigService.create_config(data: dict) -> dict
```

---

## 七、安全配置服务 (SafetyConfigService)

### 7.1 获取安全配置
```python
SafetyConfigService.get_configs(station_id: int) -> list
```

### 7.2 创建安全配置
```python
SafetyConfigService.create_config(data: dict) -> dict
```

### 7.3 更新安全配置
```python
SafetyConfigService.update_config(config_id: int, data: dict) -> dict
```

---

## 八、巡检服务 (InspectionService)

### 8.1 获取巡检计划
```python
InspectionService.get_plans(page: int, page_size: int) -> dict
```

### 8.2 创建巡检计划
```python
InspectionService.create_plan(data: dict) -> dict
```

### 8.3 获取巡检记录
```python
InspectionService.get_records(page: int, page_size: int, filters: dict) -> dict
```

### 8.4 创建巡检记录
```python
InspectionService.create_record(data: dict) -> dict
```

---

## 九、备品备件服务 (SparePartService)

### 9.1 获取备件列表
```python
SparePartService.get_parts(page: int, page_size: int) -> dict
```

### 9.2 创建备件
```python
SparePartService.create_part(data: dict) -> dict
```

### 9.3 更新数量
```python
SparePartService.update_quantity(part_id: int, quantity: int, type: str, operator_id: int) -> dict
```

---

## 十、知识库服务 (KnowledgeBaseService)

### 10.1 获取文章列表
```python
KnowledgeBaseService.get_articles(page: int, page_size: int, category: str) -> dict
```

### 10.2 创建文章
```python
KnowledgeBaseService.create_article(data: dict) -> dict
```

---

## 十一、登录日志服务 (LoginLogService)

### 11.1 获取登录日志
```python
LoginLogService.get_logs(page: int, page_size: int, username: str) -> dict
```

---

文档生成完成
