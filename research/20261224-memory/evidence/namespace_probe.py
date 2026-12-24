"""用合成的 API 版本记录核对 LangGraph 内存存储的查询与更新范围。"""

import json
from importlib.metadata import version

from langgraph.store.memory import InMemoryStore


def observe() -> dict:
    """返回同键分区、父路径查询、同键改写和来源删除后的观测。"""
    store = InMemoryStore()
    root = ("repo", "payments")
    alice, bob = (root + ("actor", name) for name in ("alice", "bob"))
    other = ("repo", "search", "actor", "alice")

    # 三条独立观察使用同一个键，测试路径是否参与记录标识。
    for path, value in [(alice, "v1"), (bob, "v2"), (other, "v3")]:
        store.put(path, "api", {"version": value})

    def rows(prefix: tuple[str, ...]) -> list[str]:
        """返回路径下全部测试记录的可读标识，排除返回顺序的影响。"""
        return sorted(
            f"{'/'.join(item.namespace)}={item.value['version']}"
            for item in store.search(prefix, limit=10)
        )

    result = {"package": version("langgraph-checkpoint"), "leaf": rows(alice),
              "project": rows(root), "parent": rows(("repo",))}
    # 共享副本由应用显式写入，来源字段只是普通数据。
    shared = root + ("shared",)
    store.put(shared, "api", {"version": "v1", "source": list(alice)})
    store.put(alice, "api", {"version": "v4"})
    result["after_update"] = rows(root)
    store.delete(alice, "api")
    result["after_delete"] = rows(root)
    return result


if __name__ == "__main__":
    actual = observe()
    print(json.dumps(actual, indent=2))
    # 只有合成数据中没有子路径的叶子才恰好只返回自己。
    a = "repo/payments/actor/alice="
    b = "repo/payments/actor/bob=v2"
    copy = "repo/payments/shared=v1"
    assert actual["leaf"] == [a + "v1"]
    assert actual["project"] == [a + "v1", b]
    assert actual["parent"] == [a + "v1", b, "repo/search/actor/alice=v3"]
    # 修改或删除来源不会自动改动应用另存的共享记录。
    assert actual["after_update"] == [a + "v4", b, copy]
    assert actual["after_delete"] == [b, copy]
