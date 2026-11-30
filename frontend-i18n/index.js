/**
 * 中文词典入口。
 *
 * dict.js 由 tools_i18n_build.py 从 i18n_zh/*.json 生成，保持可重复构建；
 * 这里额外允许运行时注入补充词条（例如机构本地化用语）。
 */
import { zhCN as generated } from './dict.js'

export const zhCN = { ...generated }

export default zhCN
