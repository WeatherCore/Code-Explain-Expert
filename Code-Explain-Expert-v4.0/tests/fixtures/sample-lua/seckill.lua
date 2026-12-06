-- sample-redis.lua（fixture）：模拟一个 Redis 秒杀资格校验脚本，
-- 用于冒烟测试验证 .lua 能被骨架提取与密度统计正确识别。
-- 参数约定：
--   KEYS[1] = 库存 key（就绪态）
--   ARGV[1] = 用户 id

-- 第一步：库存判断——key 不存在视为预热失败，直接返回 -1
local stock = redis.call('get', KEYS[1])
if stock == false then
    return -1
end

-- 第二步：库存不足直接短路，避免后面的写入
if tonumber(stock) <= 0 then
    return 1
end

-- 第三步：一人一单——同一用户重复请求直接拒绝
if redis.call('sismember', 'seckill:users:' .. KEYS[1], ARGV[1]) == 1 then
    return 2
end

-- 第四步：扣库存 + 记名单，两步在同一脚本内保持原子性
redis.call('decr', KEYS[1])
redis.call('sadd', 'seckill:users:' .. KEYS[1], ARGV[1])

return 0
