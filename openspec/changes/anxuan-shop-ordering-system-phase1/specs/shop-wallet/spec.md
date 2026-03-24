# 小店钱包与结算类型区分

## ADDED Requirements

### Requirement: 小店钱包入口
系统 SHALL 提供小店钱包入口。

#### Scenario: 展示钱包入口
- **WHEN** 店主进入主页
- **THEN** 系统展示小店钱包入口

### Requirement: 收入金额统计
系统 SHALL 统计小店收入金额。

#### Scenario: 展示收入金额
- **WHEN** 店主查看小店钱包
- **THEN** 系统展示小店累计收入金额

#### Scenario: 收入计入门店账户
- **WHEN** 用户完成线上点单支付
- **THEN** 收入金额计入安选门店收款账户

### Requirement: 结算类型区分
系统 SHALL 区分店铺自提和线上点单结算类型。

#### Scenario: 展示结算类型
- **WHEN** 店主查看结算单
- **THEN** 系统区分展示"安选门店-店铺自提"和"安选门店-线上点单"类型

#### Scenario: 财务对账明细
- **WHEN** 财务查看对账明细
- **THEN** 系统按结算类型区分展示

### Requirement: 平台服务费计算
系统 SHALL 按服务费比例计算平台服务费。

#### Scenario: 计算服务费
- **WHEN** 订单完成
- **THEN** 系统按配置的服务费比例计算平台服务费

#### Scenario: 服务费包含分账手续费
- **WHEN** 计算服务费
- **THEN** 服务费比例中包含微信商户号分账手续费

### Requirement: 门店收款
系统 SHALL 将订单金额结算至门店。

#### Scenario: 门店收款
- **WHEN** 订单完成
- **THEN** 订单金额扣除平台服务费后结算至门店

### Requirement: 开票功能
系统 SHALL 支持安选门店用户开票。

#### Scenario: 用户申请开票
- **WHEN** 用户在订单详情页申请开票
- **THEN** 系统按现有开票流程处理

### Requirement: 数据统计
系统 SHALL 提供门店数据统计。

#### Scenario: 查看数据统计
- **WHEN** 店主查看数据统计
- **THEN** 系统展示订单量、销售额等统计数据
