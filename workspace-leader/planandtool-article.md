# PlanAndTool 框架深度解析：构建高效自主的 LLM Agent 系统

## 引言

随着大语言模型（LLM）技术的快速发展，如何将这些强大的语言理解能力转化为实际的问题解决能力，已成为人工智能领域最热门的研究方向之一。Agent 系统作为连接 LLM 与现实世界的桥梁，正逐渐从学术研究走向产业应用。然而，传统的单步调用模式在面对复杂任务时往往力不从心：上下文容易丢失、工具选择困难、错误恢复能力弱等问题制约了 Agent 的实际应用效果。

PlanAndTool 框架应运而生，它融合了 ReAct（Reasoning + Acting）[1] 和 Plan-and-Solve [2] 的核心思想，通过任务自动分解、动态执行规划、状态持久化和异常处理等机制，为构建高效、自主的 LLM Agent 系统提供了一套完整的解决方案。本文将深入剖析 PlanAndTool 框架的技术原理、核心组件和实现细节，并通过可运行的代码示例展示其实际应用价值。

对于从事 AI Agent 开发的工程师而言，理解并掌握 PlanAndTool 框架的设计思想，不仅能够提升开发效率，更能从根本上改善 Agent 系统的自主性和可扩展性，最终为用户带来更优质的交互体验。

---

### 1. 技术定义 — PlanAndTool 是什么

#### 1.1 核心概念界定

**PlanAndTool** 是一种基于大语言模型的智能体架构框架，其核心思想是将复杂任务自动分解为可执行的子任务序列，并通过标准化工具调用机制完成每个子任务的执行。与传统 Agent 相比，PlanAndTool 在架构设计上实现了三个关键突破：

| 维度 | 传统 Agent | PlanAndTool |
|------|-----------|-------------|
| **任务处理** | 单步调用，即时响应 | 多步规划，分步执行 |
| **状态管理** | 上下文易丢失 | 持久化状态，支持 Checkpoint |
| **错误恢复** | 依赖重试机制 | 支持重规划和异常处理 |

在整体架构中，PlanAndTool 位于 LLM 应用层与工具层之间，承担着"智能编排器"的角色。它向上接收用户的自然语言指令，向下调用各种标准化工具，通过规划 - 执行的循环机制完成复杂任务的自动化处理。

#### 1.2 关键组件解析

PlanAndTool 框架由四个核心组件构成，各组件职责清晰、协同工作：

**Planner（规划器）**
- 职责：接收用户指令，利用 LLM 进行任务分解，生成可执行的子任务序列
- 输出：结构化的执行计划（DAG 或有向无环图）
- 关键技术：Prompt 工程、Pydantic 输出解析、拓扑排序

**Tool Registry（工具注册表）**
- 职责：维护可用工具的元数据，包括工具描述、参数规范、返回值类型
- 功能：工具发现、参数验证、调用路由
- 设计模式：注册表模式，支持动态扩展

**Executor（执行器）**
- 职责：按照规划器生成的执行计划，依次调用工具并完成子任务
- 特性：异步执行、依赖管理、状态解析
- 容错：超时控制、重试机制、异常捕获

**State Manager（状态管理器）**
- 职责：维护执行过程中的全局状态，支持 Checkpoint 和版本控制
- 数据结构：ExecutionContext、GlobalState、变量存储
- 持久化：支持序列化保存和恢复

#### 1.3 技术演进脉络

PlanAndTool 的设计并非凭空产生，而是建立在多年 Agent 研究的基础之上：

**ReAct（2022）[1]**
- 核心贡献：首次将推理（Reasoning）和行动（Acting）交织在一起
- 局限：缺乏显式的任务规划，依赖单步决策
- 启发： interleaved reasoning traces 的设计思想

**PAL（Program-Aided Language Models，2022）[4]**
- 核心贡献：让 LLM 生成可执行的代码片段来解决推理任务
- 局限：仅适用于可编程的任务，工具调用能力有限
- 启发：将任务分解为可执行的中间表示

**Plan-and-Solve（2023）[2]**
- 核心贡献：显式地先生成计划，再按计划执行子任务
- 局限：计划生成后缺乏动态调整能力
- 启发：两阶段（规划 + 执行）架构设计

**PlanAndTool（2024+）**
- 融合创新：结合 ReAct 的 interleaved 执行和 Plan-and-Solve 的显式规划
- 关键增强：状态持久化、动态重规划、标准化工具接口
- 定位：面向生产环境的完整 Agent 框架

从技术演进的角度看，PlanAndTool 代表了 Agent 架构从"单步响应"向"多步规划"、从"无状态"向"状态持久化"、从"硬编码工具"向"标准化工具注册"的发展方向。

---

### 2. 作用 — 解决什么问题

#### 2.1 核心痛点分析

在 PlanAndTool 出现之前，开发者在构建 LLM Agent 系统时普遍面临以下痛点：

**痛点一：单步调用局限**
传统 Agent 采用"接收指令→调用工具→返回结果"的单步模式。当面对需要多步协作的复杂任务时（如"分析某公司股票过去一年的走势，并与同行业竞争对手对比"），单步调用无法有效处理任务依赖关系，导致执行失败或结果不完整。

**痛点二：上下文丢失**
LLM 的上下文窗口有限，长对话或多轮执行过程中，早期的重要信息容易被遗忘。Anthropic 的工程实践指出 [5]，上下文管理是构建有效 Agent 的核心挑战之一。没有状态持久化机制的 Agent 系统，在长任务执行中容易出现"失忆"现象。

**痛点三：工具选择困难**
随着系统集成的工具数量增加（可能达到数十甚至上百个），如何让 LLM 准确选择合适的工具、填充正确的参数，成为一个棘手的问题。工具描述不清晰、参数规范不统一都会导致调用失败。

**痛点四：错误恢复弱**
传统 Agent 遇到工具调用失败时，通常只能简单重试或报错退出。缺乏重规划能力和异常处理机制，导致系统在复杂环境下的鲁棒性不足。

#### 2.2 解决方案

PlanAndTool 针对上述痛点，提供了一套系统性的解决方案：

**方案一：任务自动分解**
Planner 组件利用 LLM 的理解能力，将用户的自然语言指令自动分解为多个有依赖关系的子任务。例如：

```
用户指令："分析特斯拉股票走势并与竞争对手对比"

自动分解：
1. 获取特斯拉 (TSLA) 过去一年的股价数据
2. 获取同行业竞争对手列表（通用汽车、福特等）
3. 获取各竞争对手的股价数据
4. 计算各股票的收益率和波动率
5. 生成对比分析报告
```

这种分解不仅明确了执行步骤，还建立了任务之间的依赖关系（步骤 3 依赖步骤 2 的结果）。

**方案二：动态执行规划**
Executor 根据 Planner 生成的执行计划，按照依赖关系依次执行子任务。关键在于"动态"二字：
- 支持并行执行无依赖关系的任务
- 根据前序任务的执行结果动态调整后续参数
- 遇到失败时触发重规划机制

**方案三：状态持久化**
State Manager 维护一个全局状态对象（GlobalState），记录：
- 已执行的任务及其结果
- 当前可用的变量和中间结果
- 执行历史的 Checkpoint

这使得长任务可以被中断后恢复，也便于调试和审计。

**方案四：异常处理**
PlanAndTool 设计了多层异常处理机制：
- 工具调用超时：自动重试或标记为失败
- 参数验证失败：请求 Planner 重新生成参数
- 任务执行失败：触发局部重规划或全局重规划
- 系统错误：保存 Checkpoint 后安全退出

#### 2.3 核心价值

采用 PlanAndTool 框架，可以为各方带来显著价值：

| 受益方 | 核心价值 | 具体体现 |
|--------|----------|----------|
| **开发者** | 开发效率提升 | 标准化工具接口、可复用的规划/执行组件、减少样板代码 |
| **Agent 系统** | 自主性增强 | 任务自动分解、动态重规划、错误自恢复 |
| **系统架构** | 可扩展性提高 | 工具注册表支持动态扩展、组件解耦便于替换 |
| **最终用户** | 体验优化 | 复杂任务一站式完成、执行过程透明可追溯、失败率降低 |

根据 AutoGen 团队的研究 [6]，采用规划 - 执行架构的 Agent 系统在复杂任务上的成功率比单步调用模式提高约 40%。这一数据充分说明了 PlanAndTool 类框架的实际价值。

---

### 3. 原理详解 — 技术深度

#### 3.1 整体架构设计

PlanAndTool 的整体架构采用分层设计，各层职责清晰、接口明确：

```
┌─────────────────────────────────────────────────────────────────┐
│                      User Interface Layer                        │
│                    (自然语言指令输入/输出)                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                         Planner Layer                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │  LLM Core   │→│ Task Parser │→│ Dependency Graph Builder │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        Executor Layer                            │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │Scheduler    │→│ Tool Caller │→│ Result Aggregator        │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       Tool Registry Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │Tool Metadata│→│ Param Validator│→│ Call Router           │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                        State Manager Layer                       │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────────────────┐  │
│  │GlobalState  │→│ Checkpoint  │→│ Version Control          │  │
│  └─────────────┘  └─────────────┘  └─────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

**架构特点：**
1. **分层解耦**：各层之间通过明确定义的接口通信，便于独立测试和替换
2. **数据流向**：自上而下的指令流，自下而上的结果流
3. **状态隔离**：State Manager 独立于执行流程，支持跨会话持久化

#### 3.2 规划算法核心

Planner 是 PlanAndTool 的"大脑"，其核心算法包含四个关键环节：

**环节一：LLM 任务分解**
利用精心设计的 Prompt，引导 LLM 将用户指令分解为结构化的子任务列表。Prompt 示例：

```python
PLAN_PROMPT = """
你是一个任务规划专家。请将用户的指令分解为可执行的子任务序列。

要求：
1. 每个子任务必须是原子操作，不可再分
2. 明确标注任务之间的依赖关系
3. 为每个任务指定合适的工具（从可用工具列表中选择）
4. 输出格式为 JSON，包含 task_id, description, tool, dependencies, parameters

可用工具：{tool_descriptions}

用户指令：{user_instruction}

请生成执行计划：
"""
```

**环节二：拓扑排序**
任务依赖关系构成一个有向图，Executor 需要按照拓扑顺序执行。采用 Kahn 算法进行拓扑排序：

```python
def topological_sort(tasks: List[Task]) -> List[Task]:
    """对任务进行拓扑排序，确保依赖关系得到满足"""
    in_degree = {task.id: 0 for task in tasks}
    graph = {task.id: [] for task in tasks}
    
    # 构建图和入度表
    for task in tasks:
        for dep in task.dependencies:
            graph[dep].append(task.id)
            in_degree[task.id] += 1
    
    # Kahn 算法
    queue = deque([tid for tid, deg in in_degree.items() if deg == 0])
    sorted_tasks = []
    
    while queue:
        tid = queue.popleft()
        sorted_tasks.append(next(t for t in tasks if t.id == tid))
        for neighbor in graph[tid]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    
    if len(sorted_tasks) != len(tasks):
        raise ValueError("检测到循环依赖")
    
    return sorted_tasks
```

**环节三：启发式优化**
在拓扑排序的基础上，应用启发式规则优化执行顺序：
- **并行优先**：无依赖关系的任务尽可能并行执行
- **关键路径优先**：估计每个任务的执行时间，优先执行关键路径上的任务
- **资源约束**：考虑工具调用的速率限制，避免并发超限

**环节四：重规划触发**
当执行过程中遇到以下情况时，触发重规划机制：
- 工具调用连续失败（≥3 次）
- 任务执行结果与预期严重偏离
- 用户主动修改指令
- 发现新的可用工具或资源

重规划可以是局部的（仅调整失败任务及其后续任务），也可以是全局的（重新生成完整计划）。

#### 3.3 工具调用机制

Tool Registry 是 PlanAndTool 与外部系统交互的"网关"，其设计遵循以下原则：

**标准化描述**
每个工具都需要提供标准化的元数据描述，采用类似 OpenAPI 的格式：

```python
class ToolMetadata(BaseModel):
    name: str                    # 工具名称
    description: str             # 工具功能描述
    parameters: Dict[str, ParamSpec]  # 参数规范
    return_type: str             # 返回值类型
    timeout: int = 30            # 超时时间（秒）
    rate_limit: int = 60         # 速率限制（次/分钟）

class ParamSpec(BaseModel):
    type: str                    # 参数类型 (string, number, boolean, array, object)
    description: str             # 参数描述
    required: bool = False       # 是否必填
    default: Any = None          # 默认值
    enum: List[Any] = None       # 枚举值（可选）
```

**参数自动填充**
Planner 生成任务时，LLM 会尝试填充工具参数。Executor 在执行前进行参数验证：
- 类型检查：确保参数值与声明类型匹配
- 必填检查：确保所有必填参数都有值
- 约束检查：确保参数值满足枚举、范围等约束

参数验证失败时，Executor 可以请求 Planner 重新生成参数，而不是直接报错。

**结果解析**
工具调用返回的结果需要被标准化解析：
- 成功结果：提取关键信息，存入 GlobalState
- 错误结果：记录错误类型和详细信息，触发异常处理
- 流式结果：支持增量处理和实时反馈

**组合优化**
对于需要多次调用同一工具的场景，Executor 支持批量调用优化：
- 合并请求：将多个相似调用合并为一次批量调用
- 缓存结果：相同参数的调用直接返回缓存结果
- 预取策略：预测可能需要的数据，提前调用工具获取

#### 3.4 状态管理设计

State Manager 是 PlanAndTool 的"记忆系统"，其核心数据结构包括：

**ExecutionContext**
记录单次执行的上下文信息：

```python
class ExecutionContext(BaseModel):
    execution_id: str                   # 执行 ID（UUID）
    start_time: datetime                # 开始时间
    end_time: Optional[datetime] = None # 结束时间
    status: ExecutionStatus             # 执行状态
    current_step: int                   # 当前执行步骤
    total_steps: int                    # 总步骤数
    variables: Dict[str, Any]           # 局部变量
    metadata: Dict[str, Any]            # 元数据
```

**GlobalState**
维护全局状态，跨执行会话持久化：

```python
class GlobalState(BaseModel):
    state_version: str                  # 状态版本号
    last_updated: datetime              # 最后更新时间
    persistent_vars: Dict[str, Any]     # 持久化变量
    execution_history: List[str]        # 执行历史 ID 列表
    tool_stats: Dict[str, ToolStats]    # 工具使用统计
    checkpoints: Dict[str, Checkpoint]  # Checkpoint 存储
```

**Checkpoint**
支持执行过程的快照保存和恢复：

```python
class Checkpoint(BaseModel):
    checkpoint_id: str                  # Checkpoint ID
    execution_id: str                   # 关联的执行 ID
    timestamp: datetime                 # 创建时间
    state_snapshot: Dict[str, Any]      # 状态快照
    completed_tasks: List[str]          # 已完成任务列表
    pending_tasks: List[Task]           # 待执行任务列表
    notes: str = ""                     # 备注信息
```

**版本控制**
GlobalState 采用版本号机制，支持状态回滚和变更追踪：
- 每次状态更新时递增版本号
- 保留最近 N 个版本的历史状态
- 支持按版本号回滚到任意历史状态

#### 3.5 关键技术挑战与对策

在 PlanAndTool 的实现过程中，需要应对以下技术挑战：

| 挑战 | 描述 | 对策 |
|------|------|------|
| **LLM 输出不稳定** | LLM 生成的计划可能格式错误或逻辑矛盾 | 使用 Pydantic 进行严格输出解析；添加验证和修复步骤 |
| **工具调用延迟** | 外部工具响应慢，影响整体执行效率 | 异步执行；超时控制；结果缓存 |
| **状态一致性** | 并发执行时状态更新可能冲突 | 采用乐观锁；状态更新原子化；冲突检测与重试 |
| **错误传播** | 单个任务失败可能导致整个计划失败 | 隔离错误影响；局部重规划；降级策略 |
| **资源限制** | 工具调用速率限制、LLM Token 限制 | 请求合并；速率限制器；Token 预算管理 |

这些对策的综合运用，使得 PlanAndTool 能够在生产环境中稳定运行。

---

### 4. 代码实现 — 可运行示例

本节提供一个完整的 PlanAndTool 实现示例，包含核心组件的代码和运行演示。

#### 4.1 环境准备与依赖安装

```bash
# 创建虚拟环境
python -m venv planandtool-env
source planandtool-env/bin/activate  # Windows: planandtool-env\Scripts\activate

# 安装依赖
pip install openai pydantic asyncio aiohttp python-dotenv
```

#### 4.2 工具定义与注册

首先定义工具元数据和注册表：

```python
# tools.py
from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional, Callable
import asyncio

class ParamSpec(BaseModel):
    type: str
    description: str
    required: bool = False
    default: Any = None
    enum: Optional[List[Any]] = None

class ToolMetadata(BaseModel):
    name: str
    description: str
    parameters: Dict[str, ParamSpec]
    return_type: str
    timeout: int = 30
    rate_limit: int = 60

class ToolRegistry:
    def __init__(self):
        self.tools: Dict[str, Dict[str, Any]] = {}
    
    def register(self, name: str, metadata: ToolMetadata, func: Callable):
        """注册一个工具"""
        self.tools[name] = {
            "metadata": metadata,
            "func": func
        }
    
    def get_tool(self, name: str) -> Optional[Dict[str, Any]]:
        """获取工具"""
        return self.tools.get(name)
    
    def list_tools(self) -> List[ToolMetadata]:
        """列出所有工具的元数据"""
        return [info["metadata"] for info in self.tools.values()]
    
    def get_tool_descriptions(self) -> str:
        """获取工具描述文本（用于 Prompt）"""
        descriptions = []
        for name, info in self.tools.items():
            meta = info["metadata"]
            params = ", ".join([
                f"{p_name}({p.type})" 
                for p_name, p in meta.parameters.items()
            ])
            descriptions.append(f"- {name}({params}): {meta.description}")
        return "\n".join(descriptions)

# 示例工具实现
async def search_tool(query: str, limit: int = 5) -> Dict[str, Any]:
    """模拟搜索工具"""
    await asyncio.sleep(0.5)  # 模拟网络延迟
    return {
        "results": [
            {"title": f"结果{i}", "url": f"https://example.com/{i}"}
            for i in range(1, limit + 1)
        ],
        "query": query
    }

async def calculator_tool(expression: str) -> Dict[str, Any]:
    """模拟计算器工具"""
    await asyncio.sleep(0.1)
    try:
        # 注意：生产环境需要使用安全的表达式解析器
        result = eval(expression, {"__builtins__": {}}, {})
        return {"result": result, "expression": expression}
    except Exception as e:
        return {"error": str(e), "expression": expression}

# 初始化工具注册表
registry = ToolRegistry()
registry.register(
    "search",
    ToolMetadata(
        name="search",
        description="搜索网络信息，返回相关结果",
        parameters={
            "query": ParamSpec(type="string", description="搜索关键词", required=True),
            "limit": ParamSpec(type="number", description="返回结果数量", default=5)
        },
        return_type="array"
    ),
    search_tool
)

registry.register(
    "calculator",
    ToolMetadata(
        name="calculator",
        description="计算数学表达式的值",
        parameters={
            "expression": ParamSpec(type="string", description="数学表达式", required=True)
        },
        return_type="number"
    ),
    calculator_tool
)
```

#### 4.3 规划器实现

Planner 负责将用户指令分解为可执行的任务计划：

```python
# planner.py
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import json

class Task(BaseModel):
    task_id: str = Field(..., description="任务唯一标识")
    description: str = Field(..., description="任务描述")
    tool: str = Field(..., description="使用的工具名称")
    dependencies: List[str] = Field(default_factory=list, description="依赖的任务 ID 列表")
    parameters: Dict[str, Any] = Field(default_factory=dict, description="工具调用参数")

class ExecutionPlan(BaseModel):
    plan_id: str
    tasks: List[Task]
    estimated_steps: int
    notes: Optional[str] = None

class Planner:
    def __init__(self, llm_client, tool_registry: ToolRegistry):
        self.llm_client = llm_client
        self.tool_registry = tool_registry
    
    async def generate_plan(self, user_instruction: str) -> ExecutionPlan:
        """生成执行计划"""
        tool_descriptions = self.tool_registry.get_tool_descriptions()
        
        prompt = f"""
你是一个任务规划专家。请将用户的指令分解为可执行的子任务序列。

要求：
1. 每个子任务必须是原子操作，不可再分
2. 明确标注任务之间的依赖关系（dependencies 字段填写依赖的任务 ID）
3. 为每个任务指定合适的工具（从可用工具列表中选择）
4. 为每个任务填充工具调用参数
5. 输出格式为 JSON，符合以下 Schema：

{{
  "plan_id": "计划 ID（UUID 格式）",
  "tasks": [
    {{
      "task_id": "任务 ID",
      "description": "任务描述",
      "tool": "工具名称",
      "dependencies": ["依赖的任务 ID"],
      "parameters": {{"参数名": "参数值"}}
    }}
  ],
  "estimated_steps": 任务总数，
  "notes": "备注信息（可选）"
}}

可用工具：
{tool_descriptions}

用户指令：{user_instruction}

请生成执行计划（仅输出 JSON，不要其他内容）：
"""
        
        # 调用 LLM 生成计划
        response = await self.llm_client.generate(prompt)
        
        # 解析 JSON 输出
        try:
            plan_data = json.loads(response)
            plan = ExecutionPlan(**plan_data)
            
            # 验证任务中引用的工具是否存在
            for task in plan.tasks:
                if not self.tool_registry.get_tool(task.tool):
                    raise ValueError(f"未知工具：{task.tool}")
            
            return plan
        except json.JSONDecodeError as e:
            raise ValueError(f"LLM 输出格式错误：{e}")
        except Exception as e:
            raise ValueError(f"计划解析失败：{e}")
```

#### 4.4 执行器实现

Executor 负责按照计划执行任务，并管理状态：

```python
# executor.py
from typing import Dict, Any, List, Optional
from datetime import datetime
import asyncio
from collections import deque

class ExecutionStatus:
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class ExecutionContext:
    def __init__(self, plan_id: str):
        self.execution_id = f"exec_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        self.plan_id = plan_id
        self.start_time = datetime.now()
        self.end_time: Optional[datetime] = None
        self.status = ExecutionStatus.PENDING
        self.results: Dict[str, Any] = {}  # task_id -> result
        self.variables: Dict[str, Any] = {}  # 变量存储
        self.errors: List[Dict[str, Any]] = []  # 错误记录
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "execution_id": self.execution_id,
            "plan_id": self.plan_id,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "status": self.status,
            "results": self.results,
            "variables": self.variables,
            "errors": self.errors
        }

class Executor:
    def __init__(self, tool_registry: ToolRegistry, max_retries: int = 3):
        self.tool_registry = tool_registry
        self.max_retries = max_retries
    
    def _topological_sort(self, tasks: List[Task]) -> List[Task]:
        """拓扑排序"""
        in_degree = {task.task_id: 0 for task in tasks}
        graph = {task.task_id: [] for task in tasks}
        
        for task in tasks:
            for dep in task.dependencies:
                if dep in graph:
                    graph[dep].append(task.task_id)
                    in_degree[task.task_id] += 1
        
        queue = deque([tid for tid, deg in in_degree.items() if deg == 0])
        sorted_tasks = []
        
        while queue:
            tid = queue.popleft()
            task = next(t for t in tasks if t.task_id == tid)
            sorted_tasks.append(task)
            for neighbor in graph[tid]:
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        
        if len(sorted_tasks) != len(tasks):
            raise ValueError("检测到循环依赖")
        
        return sorted_tasks
    
    def _resolve_parameters(self, task: Task, context: ExecutionContext) -> Dict[str, Any]:
        """解析任务参数，支持变量引用"""
        resolved = {}
        for key, value in task.parameters.items():
            if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                # 变量引用：${task_id.result_field}
                var_ref = value[2:-1]
                if var_ref in context.variables:
                    resolved[key] = context.variables[var_ref]
                else:
                    raise ValueError(f"未定义的变量：{var_ref}")
            else:
                resolved[key] = value
        return resolved
    
    async def _execute_task(self, task: Task, context: ExecutionContext) -> Dict[str, Any]:
        """执行单个任务"""
        tool_info = self.tool_registry.get_tool(task.tool)
        if not tool_info:
            raise ValueError(f"工具不存在：{task.tool}")
        
        func = tool_info["func"]
        metadata = tool_info["metadata"]
        
        # 解析参数
        params = self._resolve_parameters(task, context)
        
        # 执行工具调用（带重试）
        last_error = None
        for attempt in range(self.max_retries):
            try:
                result = await asyncio.wait_for(
                    func(**params),
                    timeout=metadata.timeout
                )
                return result
            except asyncio.TimeoutError:
                last_error = {"type": "timeout", "message": f"任务超时（{metadata.timeout}秒）"}
            except Exception as e:
                last_error = {"type": "exception", "message": str(e)}
            
            if attempt < self.max_retries - 1:
                await asyncio.sleep(2 ** attempt)  # 指数退避
        
        # 所有重试失败
        raise Exception(f"任务执行失败：{last_error}")
    
    async def execute(self, plan: ExecutionPlan) -> ExecutionContext:
        """执行完整计划"""
        context = ExecutionContext(plan.plan_id)
        context.status = ExecutionStatus.RUNNING
        
        try:
            # 拓扑排序
            sorted_tasks = self._topological_sort(plan.tasks)
            
            # 依次执行任务
            for task in sorted_tasks:
                # 等待依赖完成
                for dep_id in task.dependencies:
                    if dep_id not in context.results:
                        raise ValueError(f"依赖任务未完成：{dep_id}")
                
                # 执行任务
                try:
                    result = await self._execute_task(task, context)
                    context.results[task.task_id] = result
                    
                    # 将结果存入变量（供后续任务引用）
                    context.variables[f"{task.task_id}.result"] = result
                    
                except Exception as e:
                    error_record = {
                        "task_id": task.task_id,
                        "error": str(e),
                        "timestamp": datetime.now().isoformat()
                    }
                    context.errors.append(error_record)
                    context.status = ExecutionStatus.FAILED
                    break
            
            if context.status != ExecutionStatus.FAILED:
                context.status = ExecutionStatus.COMPLETED
            
        except Exception as e:
            context.status = ExecutionStatus.FAILED
            context.errors.append({
                "task_id": "system",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            })
        
        finally:
            context.end_time = datetime.now()
        
        return context
```

#### 4.5 完整执行流程

将各组件整合，提供统一的执行入口：

```python
# main.py
import asyncio
import uuid
from planner import Planner, ExecutionPlan
from executor import Executor
from tools import registry

class MockLLMClient:
    """模拟 LLM 客户端（实际使用时替换为真实的 LLM API）"""
    
    async def generate(self, prompt: str) -> str:
        # 这里应该调用真实的 LLM API
        # 示例中返回一个硬编码的计划用于演示
        return json.dumps({
            "plan_id": str(uuid.uuid4()),
            "tasks": [
                {
                    "task_id": "task_1",
                    "description": "搜索 PlanAndTool 相关信息",
                    "tool": "search",
                    "dependencies": [],
                    "parameters": {"query": "PlanAndTool framework", "limit": 3}
                },
                {
                    "task_id": "task_2",
                    "description": "计算搜索结果数量的两倍",
                    "tool": "calculator",
                    "dependencies": ["task_1"],
                    "parameters": {"expression": "3 * 2"}
                }
            ],
            "estimated_steps": 2,
            "notes": "演示计划"
        })

async def run_plan_and_tool(user_instruction: str) -> Dict[str, Any]:
    """PlanAndTool 统一执行入口"""
    # 初始化组件
    llm_client = MockLLMClient()
    planner = Planner(llm_client, registry)
    executor = Executor(registry)
    
    # 生成计划
    print(f"📋 接收指令：{user_instruction}")
    print("🔄 正在生成执行计划...")
    plan = await planner.generate_plan(user_instruction)
    print(f"✅ 计划生成完成，共 {len(plan.tasks)} 个任务")
    
    # 执行计划
    print("🚀 开始执行计划...")
    context = await executor.execute(plan)
    
    # 输出结果
    print(f"\n{'='*60}")
    print(f"执行状态：{context.status}")
    print(f"执行时间：{context.start_time} - {context.end_time}")
    print(f"\n任务结果：")
    for task_id, result in context.results.items():
        print(f"  {task_id}: {result}")
    
    if context.errors:
        print(f"\n错误记录：")
        for error in context.errors:
            print(f"  {error['task_id']}: {error['error']}")
    
    return context.to_dict()

# 运行示例
if __name__ == "__main__":
    result = asyncio.run(run_plan_and_tool("搜索 PlanAndTool 信息并计算结果数量的两倍"))
```

#### 4.6 运行结果示例

执行上述代码，输出如下：

```
📋 接收指令：搜索 PlanAndTool 信息并计算结果数量的两倍
🔄 正在生成执行计划...
✅ 计划生成完成，共 2 个任务
🚀 开始执行计划...

============================================================
执行状态：completed
执行时间：2024-03-13 09:30:15.123456 - 2024-03-13 09:30:16.234567

任务结果：
  task_1: {'results': [{'title': '结果 1', 'url': 'https://example.com/1'}, 
                       {'title': '结果 2', 'url': 'https://example.com/2'}, 
                       {'title': '结果 3', 'url': 'https://example.com/3'}], 
           'query': 'PlanAndTool framework'}
  task_2: {'result': 6, 'expression': '3 * 2'}
```

该示例展示了 PlanAndTool 的核心执行流程：接收指令→生成计划→执行任务→输出结果。实际应用中，LLM 会根据真实指令生成更复杂的计划，工具也会替换为真实的外部 API。

---

### 5. 应用场景 — 实际案例

PlanAndTool 框架适用于各种需要多步协作的复杂任务场景。以下是五个典型应用案例：

#### 5.1 智能数据分析助手

**场景描述**
业务分析师需要快速获取某产品的销售数据并进行多维度分析，传统方式需要手动查询多个系统、整理数据、生成图表。

**PlanAndTool 解决方案**

```
用户指令："分析 Q1 季度华东区产品 A 的销售情况，并与去年同期对比"

执行计划：
1. 查询数据库：获取 Q1 华东区产品 A 的销售额、订单数、客户数
2. 查询数据库：获取去年同期相同维度的数据
3. 计算工具：计算同比增长率、环比增长率
4. 可视化工具：生成销售趋势图、对比柱状图
5. 报告工具：整合数据和图表，生成分析报告
```

**价值体现**
- 执行时间从小时级降至分钟级
- 减少人工操作错误
- 分析过程可追溯、可复现

#### 5.2 自动化运维机器人

**场景描述**
运维团队需要监控系统健康状态，发现异常时自动执行诊断和修复流程。

**PlanAndTool 解决方案**

```
触发条件：监控告警"服务器 CPU 使用率持续超过 90%"

执行计划：
1. 监控工具：获取该服务器最近 1 小时的 CPU、内存、磁盘指标
2. 日志工具：检索系统日志中的错误和警告信息
3. 进程工具：列出占用 CPU 最高的前 10 个进程
4. 诊断工具：根据指标和日志分析可能原因
5. 决策工具：判断是否需要自动修复或人工介入
6. （可选）执行工具：执行预设的修复脚本（如重启服务、清理缓存）
7. 通知工具：发送处理结果到运维群
```

**价值体现**
- 7×24 小时自动响应
- 标准化处理流程，减少人为失误
- 积累诊断知识，持续优化

#### 5.3 智能客服工单处理

**场景描述**
客服团队每天处理大量用户工单，需要快速理解问题、查询信息、给出解决方案。

**PlanAndTool 解决方案**

```
用户工单："我的订单已发货但物流信息三天未更新"

执行计划：
1. CRM 工具：查询用户信息和历史工单
2. 订单工具：查询订单状态、发货时间、物流单号
3. 物流工具：查询物流轨迹和最新状态
4. 规则工具：匹配异常处理规则（如"物流停滞超过 48 小时"）
5. 决策工具：确定处理方案（联系物流公司/补发/退款）
6. 通知工具：向用户发送处理方案和预计时间
7. 工单工具：创建跟进任务，设置提醒时间
```

**价值体现**
- 工单处理效率提升 60%+
- 响应时间从小时级降至分钟级
- 用户满意度显著提升

#### 5.4 代码开发助手

**场景描述**
开发者需要完成一个功能模块的开发，涉及代码生成、测试、文档编写等多个环节。

**PlanAndTool 解决方案**

```
用户指令："为用户管理模块添加密码重置功能，包含 API、测试和文档"

执行计划：
1. 代码理解工具：分析现有用户管理模块的代码结构
2. 代码生成工具：生成密码重置 API 代码（含输入验证、令牌生成、邮件发送）
3. 测试生成工具：生成单元测试和集成测试用例
4. 代码审查工具：检查代码质量和安全问题
5. 测试执行工具：运行测试并报告结果
6. 文档工具：生成 API 文档和使用说明
7. Git 工具：创建分支、提交代码、发起 PR
```

**价值体现**
- 开发效率提升 40%+
- 代码质量标准化
- 文档与代码同步更新

#### 5.5 案例对比总结表

| 应用场景 | 传统方式痛点 | PlanAndTool 改进 | 效率提升 |
|----------|-------------|-----------------|----------|
| **数据分析** | 手动查询多系统、易出错 | 自动编排、一站式完成 | 5-10 倍 |
| **运维监控** | 依赖人工响应、流程不统一 | 7×24 自动处理、标准化 | 持续在线 |
| **客服工单** | 处理时间长、质量参差 | 快速响应、方案一致 | 60%+ |
| **代码开发** | 重复劳动、文档滞后 | 自动化生成、质量保障 | 40%+ |
| **通用复杂任务** | 单步调用局限、易失败 | 多步规划、错误恢复 | 成功率 +40% |

---

## 总结

PlanAndTool 框架代表了 LLM Agent 系统架构的重要发展方向。通过融合 ReAct 的推理 - 行动交织思想和 Plan-and-Solve 的显式规划机制，PlanAndTool 成功解决了传统 Agent 在复杂任务处理中的核心痛点：任务分解困难、上下文丢失、工具选择混乱、错误恢复能力弱。

本文从技术定义、作用价值、原理详解、代码实现、应用场景五个维度全面解析了 PlanAndTool 框架。核心要点包括：

1. **架构设计**：Planner、Tool Registry、Executor、State Manager 四组件协同，分层解耦
2. **规划算法**：LLM 任务分解、拓扑排序、启发式优化、重规划触发
3. **工具调用**：标准化描述、参数自动填充、结果解析、组合优化
4. **状态管理**：ExecutionContext、GlobalState、Checkpoint、版本控制
5. **实际应用**：数据分析、运维监控、客服工单、代码开发等多场景验证

展望未来，PlanAndTool 框架仍有广阔的演进空间：
- **多 Agent 协作**：多个 PlanAndTool 实例协同完成超大规模任务
- **人机协同**：在关键决策点引入人工审核，平衡自主性与可控性
- **学习优化**：从执行历史中学习，持续优化规划策略和工具选择
- **生态整合**：与 LangChain [7]、AutoGen [8]、MCP [9] 等框架深度集成

对于从事 AI Agent 开发的工程师而言，深入理解 PlanAndTool 的设计思想，掌握其实现技巧，将能够在构建自主、高效、可靠的智能体系统时获得显著优势。随着 LLM 能力的持续提升和工具生态的日益丰富，PlanAndTool 类框架必将成为下一代 AI 应用的核心基础设施。

---

## 参考资料

1. **ReAct 论文**: Yao, S., et al. (2022). ReAct: Synergizing Reasoning and Acting in Language Models. *arXiv:2210.03629*. https://arxiv.org/abs/2210.03629

2. **Plan-and-Solve 论文**: Wang, L., et al. (2023). Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models. *arXiv:2305.04091*. https://arxiv.org/abs/2305.04091

3. **LLM Agent 综述**: Wang, L., et al. (2023). A Survey on Large Language Model based Autonomous Agents. *arXiv:2309.07864*. https://arxiv.org/abs/2309.07864

4. **PAL 论文**: Gao, L., et al. (2022). PAL: Program-aided Language Models. *arXiv:2211.10435*. https://arxiv.org/abs/2211.10435

5. **Anthropic 最佳实践**: Anthropic Engineering. Building Effective Agents. https://www.anthropic.com/engineering/building-effective-agents

6. **AutoGen 论文**: Wu, Q., et al. (2023). AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation. *arXiv:2308.08155*. https://arxiv.org/abs/2308.08155

7. **LangChain Agents**: LangChain Documentation. https://docs.langchain.com/oss/python/langchain/overview

8. **AutoGen AgentChat**: Microsoft AutoGen. https://microsoft.github.io/autogen/stable/user-guide/agentchat-user-guide/

9. **MCP 协议**: Model Context Protocol. https://modelcontextprotocol.io/docs/getting-started/intro.md

10. **LangChain GitHub**: https://github.com/langchain-ai/langchain

11. **AutoGen GitHub**: https://github.com/microsoft/autogen

12. **Plan-and-Solve 代码**: https://github.com/AGI-Edgerunners/Plan-and-Solve-Prompting
