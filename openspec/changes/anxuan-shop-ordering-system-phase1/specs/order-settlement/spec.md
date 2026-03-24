# 订单确认与结算功能

## ADDED Requirements

### Requirement: 订单确认页展示
系统 SHALL 展示订单确认页面。

#### Scenario: 展示订单信息
- **WHEN** 用户从购物袋点击结算
- **THEN** 系统展示订单确认页，包含商品列表、金额明细、履约方式

#### Scenario: 展示履约方式
- **WHEN** 用户查看订单确认页
- **THEN** 系统展示"门店自提"履约方式，文案为"立即提货"

### Requirement: 履约方式
系统 SHALL 仅支持门店自提履约方式。

#### Scenario: 选择门店自提
- **WHEN** 用户确认订单
- **THEN** 订单按门店自提方式履约

#### Scenario: 配送到家暂不支持
- **WHEN** 用户查看履约方式
- **THEN** 系统仅展示门店自提选项，配送到家下期扩展

### Requirement: 支付方式
系统 SHALL 支持按实际售价支付。

#### Scenario: 计算支付金额
- **WHEN** 用户确认订单
- **THEN** 支付金额 = 商品售价总和 - 会员优惠（如有）

#### Scenario: 不支持优惠券
- **WHEN** 用户确认订单
- **THEN** 本期不支持使用优惠券、优惠活动

### Requirement: 订单创建
系统 SHALL 创建线上点单订单。

#### Scenario: 创建订单成功
- **WHEN** 用户支付成功
- **THEN** 系统创建订单，订单类型为"门店自提-线上点单"，业务类型为"线上点单"

#### Scenario: 订单同步中台
- **WHEN** 订单创建成功
- **THEN** 订单数据同步至中台展示，OMS不展示

### Requirement: 订单核销
系统 SHALL 复用安选自提履约的核销链路。

#### Scenario: 生成提货码
- **WHEN** 订单支付成功
- **THEN** 系统生成提货码，用户可在"待提货"中查看

#### Scenario: 店主核销订单
- **WHEN** 店主扫描用户提货码
- **THEN** 系统完成订单核销

### Requirement: 订单售后
系统 SHALL 复用安选自提售后流程。

#### Scenario: 用户发起售后
- **WHEN** 用户需要售后
- **THEN** 系统按现有自提售后流程处理

#### Scenario: 店主协助售后
- **WHEN** 店主协助用户发起售后
- **THEN** 系统按现有自提售后流程处理
