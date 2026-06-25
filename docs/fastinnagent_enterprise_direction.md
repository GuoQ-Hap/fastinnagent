# Fastinnagent 企业级 Agent 方向

## 定位

Fastinnagent 是从 PMC 库存供应链 Agent 演进出来的企业级 Agent 落地框架。它不只追求模型会回答问题，而是把模型、工具、数据、知识、审批、协同和审计放到同一个受控执行框架里。

目标定位：

```text
通用企业 Agent 平台骨架
  -> 可挂载 PMC、采购、财务、销售、HR、客服等业务域
  -> 支持稳定流程和动态 Agentic 流程并存
  -> 支持真实企业系统接入和人工审批闭环
```

## 从 REANENT 到 Fastinnagent

原始 REANENT 更偏 PMC 业务 Agent 原型：

- 意图识别
- 固定计划
- 工具调用
- 库存规则计算
- 简单 RAG
- 状态流转

Fastinnagent 的演进方向是企业落地：

- 企业 Agent 总路由
- 多业务域插件
- 统一工具协议
- 统一连接器
- RAG / Graph metadata / GraphRAG 扩展
- 长期记忆在线检索
- 人工确认和审批
- 企业协同入口
- 审计、回放、评测和成本治理

## 四条执行通道

Fastinnagent 先抽象四条执行通道：

| 通道 | 适合场景 | 说明 |
| --- | --- | --- |
| Classic | 标准、只读、规则明确任务 | 稳定、可测试、可审计 |
| Agentic | 多步骤、路径不确定任务 | 模型根据 observation 动态选择下一步 |
| Workflow | 审批、写回、人工确认任务 | 进入企业流程系统 |
| Knowledge | SOP、规则、字段、制度问题 | 优先走知识/RAG/图谱元数据 |

初始代码入口：

```text
src/pmc_agent/enterprise_router.py
```

## 推荐目标架构

```mermaid
flowchart TD
  A["用户请求"] --> B["Fastinnagent 总入口"]
  B --> C["EnterpriseAgentRouter"]
  C --> D["Classic 稳定链路"]
  C --> E["Agentic 动态链路"]
  C --> F["Workflow 审批链路"]
  C --> G["Knowledge 知识链路"]

  D --> H["统一工具层"]
  E --> H
  F --> H
  G --> H

  H --> I["统一连接器层"]
  I --> J["数据库 / ERP / CRM / OA / 飞书 / 企微 / Neo4j / Milvus"]

  H --> K["权限与审计"]
  K --> L["日志 / 回放 / 评测 / 成本控制"]
```

## 第一阶段目标

第一阶段不要急着改所有业务代码，先把企业通用骨架抽出来：

1. 建立 `EnterpriseAgentRouter`，自动选择执行通道。
2. 定义统一 ToolSpec，描述工具输入、输出、风险等级和权限。
3. 定义 ConnectorSpec，描述数据源、只读/可写、超时、认证和审计。
4. 定义 HumanApprovalPolicy，把高风险动作拦到审批链路。
5. 把 PMC 作为第一个业务域保留，不再让 PMC 概念污染平台核心。

## 关键原则

企业 Agent 的核心不是让模型无限自由，而是让模型在受控边界内变得有用：

```text
只读查询可以自动执行
草稿建议需要标记为 draft
写回动作必须授权
高风险动作必须审批
所有工具调用必须留痕
所有模型决策必须可回放
```
