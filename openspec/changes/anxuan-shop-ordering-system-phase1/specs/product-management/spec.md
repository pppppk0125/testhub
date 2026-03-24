# 商品上下架管理与库存同步

## ADDED Requirements

### Requirement: 商品默认下架
系统 SHALL 将同步的商品默认设置为下架状态。

#### Scenario: 新商品同步默认下架
- **WHEN** 商品首次同步至线上小店
- **THEN** 商品默认为下架状态，不在用户端展示

### Requirement: 商品上架
系统 SHALL 支持店主上架商品。

#### Scenario: 单个商品上架
- **WHEN** 店主将商品设置为上架
- **THEN** 商品在用户端商品列表中展示并可购买

#### Scenario: 批量商品上架
- **WHEN** 店主批量选择商品并点击上架
- **THEN** 选中的商品全部在用户端展示

### Requirement: 商品下架
系统 SHALL 支持店主下架商品。

#### Scenario: 单个商品下架
- **WHEN** 店主将商品设置为下架
- **THEN** 商品在用户端不展示，已加购的商品可继续结算

#### Scenario: 批量商品下架
- **WHEN** 店主批量选择商品并点击下架
- **THEN** 选中的商品全部在用户端隐藏

### Requirement: 商品信息展示
系统 SHALL 展示商品的完整信息。

#### Scenario: 展示商品基本信息
- **WHEN** 店主查看商品列表
- **THEN** 系统展示商品图、商品名称、卖点、门店销售数量、商品库存、商品售价

#### Scenario: 会员价展示
- **WHEN** 用户为会员身份
- **THEN** 安选商品展示会员价

#### Scenario: 售价展示
- **WHEN** 用户为非会员身份
- **THEN** 安选商品展示售价

### Requirement: 商品分类
系统 SHALL 按一级营销类目分类商品。

#### Scenario: 展示商品分类
- **WHEN** 用户浏览商品列表
- **THEN** 商品按远方商品一级营销类目分类展示

### Requirement: 商品排序切换
系统 SHALL 支持多维度排序。

#### Scenario: 按销量排序
- **WHEN** 用户选择销量排序
- **THEN** 商品按销量由高到低排序

#### Scenario: 按金额排序
- **WHEN** 用户选择金额排序
- **THEN** 商品按售价由低到高排序

#### Scenario: 库存不足筛选
- **WHEN** 用户选择已售罄筛选
- **THEN** 系统仅展示库存为0的商品

### Requirement: 商品搜索
系统 SHALL 支持商品搜索功能。

#### Scenario: 搜索远方商品
- **WHEN** 用户输入关键词搜索
- **THEN** 系统在远方商品中匹配并返回结果

#### Scenario: 搜索自营商品
- **WHEN** 用户输入关键词搜索
- **THEN** 系统在自营商品中匹配并返回结果

### Requirement: 商品库存同步
系统 SHALL 同步收银系统的库存数据。

#### Scenario: 库存实时同步
- **WHEN** 收银系统库存发生变化
- **THEN** 点单系统同步更新库存数量

#### Scenario: 库存不足提示
- **WHEN** 商品库存为0
- **THEN** 商品展示为已售罄状态
