-- sample-unlock.lua（fixture）：分布式锁释放脚本，带函数形态，
-- 用于验证骨架能识别 Lua 的函数声明（function / local function / x = function）。

-- compareAndDel（比较并删除）：只有持有者本人才允许释放锁
local function compareAndDel(lockKey, token)
    -- GET 比对标识：防止误删别人超时后重新抢到的锁
    if redis.call('get', lockKey) == token then
        -- 标识一致才删，DEL 返回受影响 key 数
        return redis.call('del', lockKey)
    end
    -- 标识不一致：锁已易主或已过期，绝不误删
    return 0
end

-- 主流程：Redis 加载脚本时直接顺序执行下面两句
local key = KEYS[1]
local token = ARGV[1]

-- 调用上面的函数完成原子释放
return compareAndDel(key, token)
