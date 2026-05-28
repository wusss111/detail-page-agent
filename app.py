import streamlit as st
import json
import os

from config import DEEPSEEK_API_KEY, HTTP_PROXY, HTTPS_PROXY
from agents.selling_point import SellingPointAgent
from agents.audience import AudienceAgent
from agents.copywriter import CopywriterAgent
from agents.reviewer import ReviewerAgent
from agents.optimizer import OptimizerAgent
from pipeline.manager import PipelineManager

st.set_page_config(
    page_title="AI 详情页文案智能体",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ===== Sidebar =====
with st.sidebar:
    st.title("⚙️ 配置")

    api_key = st.text_input(
        "DeepSeek API Key",
        value=DEEPSEEK_API_KEY,
        type="password",
        help="从 platform.deepseek.com 获取",
    )
    if api_key:
        os.environ["DEEPSEEK_API_KEY"] = api_key

    proxy_url = st.text_input(
        "代理地址（VPN 用户填写）",
        value=HTTPS_PROXY or HTTP_PROXY,
        placeholder="例如：http://127.0.0.1:7890",
        help="如果开了 VPN/代理，填上代理地址。留空则不使用代理",
    )
    if proxy_url:
        os.environ["HTTPS_PROXY"] = proxy_url
        os.environ["HTTP_PROXY"] = proxy_url

    st.divider()

    st.markdown("### 📋 使用步骤")
    st.markdown("1. 填写 DeepSeek API Key")
    st.markdown("2. 开了 VPN 就填代理地址")
    st.markdown("3. 在右侧填写产品信息")
    st.markdown("4. 点击「开始生成」")
    st.markdown("5. 观察 5 个 AI Agent 协作")
    st.markdown("6. 获取完整详情页文案")

    st.divider()

    st.markdown("### 🤖 5 个 AI 角色")
    st.markdown("1. **卖点分析师** — 挖掘产品核心卖点")
    st.markdown("2. **人群分析师** — 洞察目标消费人群")
    st.markdown("3. **文案策划师** — 创作详情页文案")
    st.markdown("4. **AI 评审员** — 8 维质量评审")
    st.markdown("5. **优化迭代师** — 按意见修改优化")

    st.divider()
    st.caption("基于 DeepSeek API | 多 Agent 协作架构")

# ===== Main Area =====
st.title("📝 AI 详情页文案智能体")
st.caption("基于多 Agent 协作的电商详情页文案自动生成系统 — 5 个 AI 专家分工协作，从分析到优化全流程自动化")

# ===== 表单区 =====
st.subheader("📦 产品信息")

col1, col2 = st.columns(2)
with col1:
    product_name = st.text_input("产品名称 *", placeholder="例如：XX品牌玻尿酸补水面膜")
    category = st.selectbox("产品类目 *", ["美妆个护", "服饰鞋包", "3C数码", "食品饮料", "家居用品", "母婴用品", "运动户外", "其他"])
    price_range = st.text_input("价格区间 *", placeholder="例如：¥99-199")
    specs = st.text_area("核心参数/规格", placeholder="例如：30ml/盒，含三重玻尿酸，适合所有肤质...", height=80)

with col2:
    brand_tone = st.text_input("品牌调性", placeholder="例如：北欧简约、年轻潮流、专业科技感...")
    target_audience = st.text_input("目标人群", placeholder="例如：22-35岁都市女性，注重护肤的上班族")
    platform = st.selectbox("目标平台", ["天猫", "京东", "抖音", "拼多多", "小红书"])
    extra_info = st.text_area("补充描述", placeholder="其他需要补充的信息，如竞品信息、特殊需求等...", height=80)

generate_btn = st.button("🚀 开始生成", type="primary", use_container_width=True, disabled=not api_key)

if not api_key:
    st.warning("⚠️ 请先在左侧边栏填写 DeepSeek API Key")

# ===== 生成逻辑 =====
if generate_btn and api_key:
    if not product_name or not price_range:
        st.error("请至少填写产品名称和价格区间")
    else:
        form_data = {
            "product_name": product_name,
            "category": category,
            "price_range": price_range,
            "specs": specs,
            "brand_tone": brand_tone,
            "target_audience": target_audience,
            "platform": platform,
            "extra_info": extra_info,
        }

        # 创建进度显示区
        st.divider()
        st.subheader("🔄 协作进度")

        progress_placeholders = {}
        agent_labels = {
            "selling_point": "1. 卖点分析师",
            "audience": "2. 人群分析师",
            "copywriter": "3. 文案策划师",
            "reviewer": "4. AI 评审员",
            "optimizer": "5. 优化迭代师",
        }
        agent_icons = {"running": "🔄", "done": "✅", "pending": "⏳"}

        for key, label in agent_labels.items():
            progress_placeholders[key] = st.empty()
            progress_placeholders[key].markdown(f"⏳ {label} · 等待中")

        # 结果存放区
        result_container = st.empty()
        review_container = st.empty()

        # Agent 详细输出 expander
        detail_containers = {}
        for key, label in agent_labels.items():
            detail_containers[key] = st.empty()

        def progress_callback(agent_name, status):
            if agent_name == "done":
                return
            label = agent_labels.get(agent_name, agent_name)
            icon = agent_icons.get(status, "⏳")
            if status == "done":
                progress_placeholders[agent_name].markdown(f"{icon} {label} · 已完成")
            elif status == "running":
                progress_placeholders[agent_name].markdown(f"{icon} {label} · 生成中...")
            else:
                progress_placeholders[agent_name].markdown(f"{icon} {label} · {status}")

        # 构建 Agent 实例并执行
        with st.spinner("AI Agent 协作中..."):
            agents = {
                "selling_point": SellingPointAgent(),
                "audience": AudienceAgent(),
                "copywriter": CopywriterAgent(),
                "reviewer": ReviewerAgent(),
                "optimizer": OptimizerAgent(),
            }
            pipeline = PipelineManager(agents)
            state = pipeline.run(form_data, progress_callback=progress_callback)

        # ===== 结果展示 =====
        st.divider()
        st.subheader("📄 最终文案")

        final_copy = state.get("copywriter_output", "")
        final_score = state.get("final_score", 0)
        review_loops = state.get("review_loops", 0)

        # 评分标签
        score_color = "green" if final_score >= 80 else "orange" if final_score >= 70 else "red"
        st.markdown(
            f"综合评分：<span style='color:{score_color};font-size:24px;font-weight:bold'>{final_score} 分</span>"
            f" | 评审-优化循环：{review_loops} 轮",
            unsafe_allow_html=True,
        )

        # 文案展示
        with st.container(border=True):
            st.markdown(final_copy)

        # 操作按钮
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            st.download_button(
                "📥 下载 Markdown",
                data=final_copy,
                file_name=f"{product_name}_详情页文案.md",
                mime="text/markdown",
                use_container_width=True,
            )
        with col_btn2:
            st.button("📋 一键复制", use_container_width=True, help="点击后文案已展示在上方，可用鼠标选中复制")

        # ===== 评审报告 =====
        st.divider()
        st.subheader("📊 评审报告")
        try:
            review_text = state.get("reviewer_output", "{}")
            review = _parse_review(review_text)
            if review:
                scores = review.get("scores", {})
                if scores:
                    import pandas as pd

                    dimension_labels = {
                        "sell_point_accuracy": "卖点准确度",
                        "audience_match": "人群匹配度",
                        "title_appeal": "标题吸引力",
                        "fluency": "文案流畅度",
                        "logic_structure": "逻辑结构",
                        "brand_consistency": "品牌一致性",
                        "compliance": "合规性",
                        "conversion_potential": "转化潜力",
                    }
                    score_data = []
                    for key, cn_label in dimension_labels.items():
                        score_data.append({
                            "维度": cn_label,
                            "评分": scores.get(key, 0),
                        })
                    df = pd.DataFrame(score_data)
                    st.bar_chart(df.set_index("维度"), use_container_width=True, height=300)

                # 优点和问题
                col_a, col_b = st.columns(2)
                with col_a:
                    st.markdown("**✅ 优点**")
                    strengths = review.get("strengths", [])
                    if strengths:
                        for s in strengths:
                            st.markdown(f"- {s}")
                    else:
                        st.caption("暂无")

                with col_b:
                    st.markdown("**⚠️ 问题与建议**")
                    issues = review.get("issues", [])
                    if issues:
                        for issue in issues:
                            sev = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(issue.get("severity", ""), "⚪")
                            st.markdown(f"{sev} **{issue.get('dimension', '')}**：{issue.get('description', '')}")
                            st.caption(f"  建议：{issue.get('suggestion', '')}")
                    else:
                        st.caption("暂无")

                # 总体评语
                st.markdown("**💬 总体评语**")
                st.info(review.get("overall_comment", "无"))
        except Exception:
            st.caption("评审报告解析失败，请查看原始输出")
            with st.expander("查看原始评审数据"):
                st.text(state.get("reviewer_output", ""))

        # ===== 中间产出详情 =====
        st.divider()
        st.subheader("🔍 查看各 Agent 详细产出")
        agent_outputs = [
            ("selling_point", "卖点分析师", state.get("selling_point_output", ""), state.get("selling_point_elapsed", 0)),
            ("audience", "人群分析师", state.get("audience_output", ""), state.get("audience_elapsed", 0)),
            ("copywriter", "文案策划师", state.get("copywriter_output", ""), state.get("copywriter_elapsed", 0)),
            ("reviewer", "AI 评审员", state.get("reviewer_output", ""), state.get("reviewer_elapsed", 0)),
        ]
        if state.get("optimizer_output"):
            agent_outputs.append(("optimizer", "优化迭代师", state.get("optimizer_output", ""), state.get("optimizer_elapsed", 0)))

        for key, label, output, elapsed in agent_outputs:
            with st.expander(f"{label} · 耗时 {elapsed}s"):
                st.markdown(output)

        st.success(f"✅ 生成完成！5 个 AI Agent 协作完成，耗时共约 {sum(state.get(k+'_elapsed', 0) for k in agent_labels):.1f}s")


def _parse_review(review_text: str) -> dict:
    try:
        return json.loads(review_text)
    except json.JSONDecodeError:
        pass
    if "```json" in review_text:
        start = review_text.index("```json") + 7
        end = review_text.index("```", start)
        try:
            return json.loads(review_text[start:end].strip())
        except json.JSONDecodeError:
            pass
    if "```" in review_text:
        start = review_text.index("```") + 3
        end = review_text.index("```", start)
        try:
            return json.loads(review_text[start:end].strip())
        except json.JSONDecodeError:
            pass
    try:
        start = review_text.index("{")
        end = review_text.rindex("}") + 1
        return json.loads(review_text[start:end])
    except (json.JSONDecodeError, ValueError):
        pass
    return {}
