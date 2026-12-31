# EPUBtoAudiobook Waffo 审核提交材料（2026-12-30 自查）

站点 https://epubtoaudiobook.online
产品：Pro Monthly $4.99/month、Pro Yearly $39/year（Best value），Free $0。
pay/status 实测：environment=test, ready=true, keysBound=true,
sign_in_ready=true，产品金额 4.99/39.00 USD subscription。

## 全站一致性自查（已修）
- 页眉徽标 id=plan-badge，account.js 按 /api/auth/me 同步：
  游客 Free · no sign-in / 登录 Free plan / Pro · active /
  Pro Yearly · active。全站（含 terms/privacy/account）已部署验证。
- Free 统一口径：150,000 字符/次、标准速度、4 核心音色、
  章节 WAV+基础 M4B、个人使用（首页/内页/定价/对比表/FAQ/
  条款/README 一致）。修掉 account 页 "unlimited" 与信任条
  "8 natural voices" 两处矛盾。
- Pro 当前权益统一：无字符上限、全部8音色、WAV+M4B、商用
  （云端/批量/发音词典/项目历史/M4B母带/多语言/优先队列均为
  planned，非当前权益）。
- 价格全站仅 $0/$3.25(年付折算)/$4.99/$39，无旧价。
- 条款：自动续费、取消 hello@epubtoaudiobook.online 主题
  Cancel Pro 提前 24h、14 天全额退款、违约责任、DRM 不移除。
- 隐私：Free 本地处理不上传；Pro 云端仅上传生成所需文本；
  Google 登录数据、Waffo 付款不存卡号、session cookie 已披露。
- 页脚 Terms/Privacy/Pricing 链接公开可点；hello@ 明文链接
  （注意 CF 邮箱混淆可能改写，审核前浏览器目视确认）。

## 提交前剩余（浏览器/Alexander）
1. test 结账月付+年付各一单（游客直达收银台），确认账户页
   Pro 权益/到期、页眉徽标变 Pro · active。
2. Waffo 后台提交审核：站点 URL、产品说明用上文口径，
   测试账号 waffotester@gmail.com（自动 Pro Yearly）。
3. 过审后切 prod：WAFFO_PRIVATE_KEY 粘贴注入、
   WAFFO_ENVIRONMENT=prod、重跑 admin-setup、验真实价与
   pay/status、清 test 文案（account.js test_mode 分支自动切换）。

## 2026-12-30 退回整改
- 条款新增 Privacy and your data rights 章节（访问/更正/删除/反对限制/可携，GDPR/CCPA，30天回复，不卖数据）；隐私页同步 Your data rights。
- Pro 现权益统一：无字符上限、全部8音色、商用、WAV+M4B。云端整本/批量书库/多语言/发音词典/项目历史/M4B母带/年付优先队列全站改 Coming soon (planned)，首页/定价/对比表/内页/FAQ/条款/隐私/账户页一致，价格 $4.99/$39 不变。

## 2026-12-31 03:37 退回整改
- 上轮 planned 口径仍被退：本轮把未上线功能名从首页/定价卡/对比表/
  内页/FAQ/JSON-LD/工具状态条/账户页动态文案全部删除，只在条款保留
  planned 非当前权益声明、隐私保留未来云端披露。
- API accountView 删除 cloud_fast_lane/cloud_voices/batch_queue/
  pronunciation_dictionary/priority_queue=true 字段，改当前权益字段 +
  planned_features_not_included 清单；account.js 徽标改 billing_period。
- 价格 $4.99/$39 不变。
