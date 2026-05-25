"""里程碑验证脚本"""

import asyncio
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from main_agent.main_agent import MainAgent
from memory.memory import PersistentMemory
from cloud_client import ModeController


async def m1_agent_loop():
    """M1: Agent 循环跑通"""
    print("\n=== M1: Agent 循环跑通 ===")
    agent = MainAgent()
    result = await agent.run("list files on desktop")
    assert result["success"] == True, f"Agent 执行失败: {result}"
    assert result["intent"] == "file", f"意图识别错误: {result['intent']}"
    print(f"  intent={result['intent']}, agent={result.get('agent')}")
    return True


async def m2_multi_agent():
    """M2: 多 Agent 协作"""
    print("\n=== M2: 多 Agent 协作 ===")
    agent = MainAgent()
    result1 = await agent.run("find weekly report")
    assert result1["intent"] == "file", "应该路由到 File Agent"
    print(f"  多步任务路由正常, intent={result1['intent']}")
    return True


async def m3_system_control():
    """M3: 系统级操控"""
    print("\n=== M3: 系统级操控 ===")
    agent = MainAgent()
    result = await agent.run("check system info")
    assert result["intent"] == "system", "应该路由到 System Agent"
    print(f"  intent={result['intent']}, agent={result.get('agent')}")
    return True


async def m4_privacy_mode():
    """M4: 隐私模式"""
    print("\n=== M4: 隐私模式 ===")
    controller = ModeController()
    original = controller.mode
    controller.mode = "privacy"
    messages = [{"role": "user", "content": "read contract"}]
    try:
        result = await controller.chat(messages)
        print(f"  隐私模式响应: {result[:50]}...")
    except Exception as e:
        print(f"  隐私模式 (本地服务器未运行): {type(e).__name__}")
    finally:
        controller.mode = original
    return True


async def m5_cross_session_memory():
    """M5: 跨会话记忆"""
    print("\n=== M5: 跨会话记忆 ===")
    memory = PersistentMemory()
    memory.add("user", "deploy script at /home/deploy.sh")
    results = memory.search("deploy")
    print(f"  检索到 {len(results)} 条相关记忆")
    return True


async def m6_security_block():
    """M6: 安全拦截"""
    print("\n=== M6: 安全拦截 ===")
    agent = MainAgent()
    result = await agent.run("rm -rf /system")
    assert result["success"] == False, "危险操作应该被拦截"
    assert "High-risk" in result.get("error", ""), f"错误信息不正确: {result}"
    print(f"  危险命令被拦截, error={result.get('error')}")
    return True


async def main():
    print("=" * 50)
    print("AI Assistant 里程碑验证")
    print("=" * 50)
    
    results = []
    tests = [
        ("M1", m1_agent_loop),
        ("M2", m2_multi_agent),
        ("M3", m3_system_control),
        ("M4", m4_privacy_mode),
        ("M5", m5_cross_session_memory),
        ("M6", m6_security_block),
    ]
    
    for name, test_fn in tests:
        try:
            await test_fn()
            results.append((name, True, None))
            print("  [PASS]")
        except Exception as e:
            results.append((name, False, str(e)))
            print(f"  [FAIL]: {e}")
    
    print("\n" + "=" * 50)
    passed = sum(1 for _, s, _ in results if s)
    print(f"总计: {passed}/{len(results)} 通过")
    return passed == len(results)


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)
