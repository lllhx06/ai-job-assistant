/**
 * 前端公共脚本入口。
 *
 * 当前阶段先保持轻量，只负责基础交互演示。
 * 后续会逐步扩展为统一的 API 调用、错误提示、表单校验模块。
 */

document.addEventListener("DOMContentLoaded", () => {
    const healthButton = document.querySelector("[data-action='check-health']");
    const healthResult = document.querySelector("[data-role='health-result']");
    const authForms = document.querySelectorAll("[data-auth-form]");
    const logoutButton = document.querySelector("[data-action='logout-button']");
    const jdForm = document.querySelector("[data-jd-form]");
    const fillJdDemoButton = document.querySelector("[data-action='fill-jd-demo']");
    const introForm = document.querySelector("[data-intro-form]");
    const fillIntroDemoButton = document.querySelector("[data-action='fill-intro-demo']");
    const interviewForm = document.querySelector("[data-interview-form]");
    const fillInterviewDemoButton = document.querySelector("[data-action='fill-interview-demo']");
    const resumeForm = document.querySelector("[data-resume-form]");
    const mockStartForm = document.querySelector("[data-mock-start-form]");
    const mockReplyForm = document.querySelector("[data-mock-reply-form]");
    const fillMockDemoButton = document.querySelector("[data-action='fill-mock-demo']");
    const reportDeleteButtons = document.querySelectorAll("[data-action='delete-report']");
    const reportContinueLinks = document.querySelectorAll("[data-role='report-continue-link']");
    const reportPageStateNode = document.querySelector("[data-role='report-page-state']");
    const copyResultButtons = document.querySelectorAll("[data-role='copy-result-button']");
    const shareResultButtons = document.querySelectorAll("[data-role='share-result-button']");
    let currentMockSessionId = null;
    let currentMockReportId = null;

    if (healthButton && healthResult) {
        healthButton.addEventListener("click", async () => {
            healthButton.disabled = true;
            healthButton.textContent = "检测中...";
            healthResult.textContent = "正在检查服务状态...";

            try {
                const response = await fetch("/api/v1/system/health");
                const payload = await response.json();

                if (payload.code === 0) {
                    healthResult.textContent = `服务状态：${payload.data.status}，应用名称：${payload.data.app_name}`;
                } else {
                    healthResult.textContent = "服务已响应，但返回了业务异常。";
                }
            } catch (error) {
                healthResult.textContent = "健康检查失败，请确认服务是否启动。";
                console.error("健康检查请求失败：", error);
            } finally {
                healthButton.disabled = false;
                healthButton.textContent = "检查服务状态";
            }
        });
    }

    authForms.forEach((form) => {
        form.addEventListener("submit", async (event) => {
            event.preventDefault();

            const messageNode = form.querySelector("[data-role='form-message']");
            const submitButton = form.querySelector("button[type='submit']");
            const endpoint = form.dataset.endpoint;
            const redirectTo = form.dataset.redirect;
            const payload = Object.fromEntries(new FormData(form).entries());

            messageNode.className = "form-message";
            messageNode.textContent = "提交中，请稍候...";
            submitButton.disabled = true;

            try {
                const response = await fetch(endpoint, {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify(payload),
                });
                const result = await response.json();

                if (response.ok && result.code === 0) {
                    messageNode.classList.add("is-success");
                    messageNode.textContent = result.message;
                    window.setTimeout(() => {
                        window.location.href = redirectTo;
                    }, 500);
                } else {
                    messageNode.classList.add("is-error");
                    messageNode.textContent = result.message || "提交失败，请稍后重试。";
                }
            } catch (error) {
                messageNode.classList.add("is-error");
                messageNode.textContent = "网络请求失败，请确认服务是否正常。";
                console.error("账号请求失败：", error);
            } finally {
                submitButton.disabled = false;
            }
        });
    });

    if (logoutButton) {
        logoutButton.addEventListener("click", async () => {
            try {
                await fetch("/api/v1/auth/logout", {
                    method: "POST",
                });
            } finally {
                window.location.href = "/";
            }
        });
    }

    if (fillJdDemoButton) {
        fillJdDemoButton.addEventListener("click", () => {
            const textarea = document.querySelector("#jd-text");
            if (!textarea) {
                return;
            }

            textarea.value = [
                "岗位名称：Python 后端开发实习生",
                "岗位职责：",
                "1. 参与 Web 后端接口开发与维护；",
                "2. 协助完成 MySQL 数据库设计与接口联调；",
                "3. 参与业务需求分析、问题排查与性能优化；",
                "任职要求：",
                "1. 熟悉 Python 语言，了解 Flask 或 Django；",
                "2. 掌握 MySQL、Redis 等基础数据库与缓存知识；",
                "3. 具备良好的沟通能力、学习能力和项目实践经验；",
                "4. 有实际项目、实习经历者优先。",
            ].join("\n");
        });
    }

    if (jdForm) {
        jdForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const formMessage = jdForm.querySelector("[data-role='jd-form-message']");
            const submitButton = jdForm.querySelector("button[type='submit']");
            const emptyState = document.querySelector("[data-role='jd-empty-state']");
            const resultContent = document.querySelector("[data-role='jd-result-content']");
            const textarea = jdForm.querySelector("#jd-text");

            formMessage.className = "form-message";
            formMessage.textContent = "正在分析岗位 JD，请稍候...";
            submitButton.disabled = true;

            try {
                const response = await fetch("/api/v1/jd/analyze", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        jd_text: textarea.value,
                    }),
                });
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    formMessage.classList.add("is-error");
                    formMessage.textContent = result.message || "分析失败，请稍后重试。";
                    return;
                }

                renderJdAnalysisResult(result.data);
                emptyState.hidden = true;
                resultContent.hidden = false;
                formMessage.classList.add("is-success");
                formMessage.textContent = "JD 分析完成，可以继续优化你的求职准备了。";
            } catch (error) {
                formMessage.classList.add("is-error");
                formMessage.textContent = "网络请求失败，请确认服务是否正常。";
                console.error("JD 分析请求失败：", error);
            } finally {
                submitButton.disabled = false;
            }
        });
    }

    if (fillIntroDemoButton) {
        fillIntroDemoButton.addEventListener("click", () => {
            const targetRole = document.querySelector("#target-role");
            const major = document.querySelector("#major");
            const education = document.querySelector("#education");
            const projectExperience = document.querySelector("#project-experience");

            if (!targetRole || !major || !education || !projectExperience) {
                return;
            }

            targetRole.value = "Python 后端开发实习生";
            major.value = "计算机科学与技术";
            education.value = "本科应届毕业生";
            projectExperience.value =
                "独立完成一个基于 Flask 的校园二手交易平台，负责后端接口设计、MySQL 数据库建模、登录鉴权和项目部署，并在开发过程中完成问题排查和接口联调。";
        });
    }

    if (introForm) {
        introForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const formMessage = introForm.querySelector("[data-role='intro-form-message']");
            const submitButton = introForm.querySelector("button[type='submit']");
            const emptyState = document.querySelector("[data-role='intro-empty-state']");
            const resultContent = document.querySelector("[data-role='intro-result-content']");
            const payload = Object.fromEntries(new FormData(introForm).entries());

            formMessage.className = "form-message";
            formMessage.textContent = "正在生成自我介绍，请稍候...";
            submitButton.disabled = true;

            try {
                const response = await fetch("/api/v1/intro/generate", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify(payload),
                });
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    formMessage.classList.add("is-error");
                    formMessage.textContent = result.message || "生成失败，请稍后重试。";
                    return;
                }

                renderIntroGenerationResult(result.data);
                emptyState.hidden = true;
                resultContent.hidden = false;
                formMessage.classList.add("is-success");
                formMessage.textContent = "自我介绍生成完成，可以开始练习表达了。";
            } catch (error) {
                formMessage.classList.add("is-error");
                formMessage.textContent = "网络请求失败，请确认服务是否正常。";
                console.error("自我介绍生成请求失败：", error);
            } finally {
                submitButton.disabled = false;
            }
        });
    }

    if (fillInterviewDemoButton) {
        fillInterviewDemoButton.addEventListener("click", () => {
            const roleName = document.querySelector("#interview-role-name");
            const jdText = document.querySelector("#interview-jd-text");

            if (!roleName || !jdText) {
                return;
            }

            roleName.value = "Python 后端开发实习生";
            jdText.value =
                "岗位职责：参与 Python Web 后端接口开发与维护，熟悉 Flask、MySQL、Redis，具备项目实践经验、问题排查能力和良好沟通能力。";
        });
    }

    if (interviewForm) {
        interviewForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const formMessage = interviewForm.querySelector("[data-role='interview-form-message']");
            const submitButton = interviewForm.querySelector("button[type='submit']");
            const emptyState = document.querySelector("[data-role='interview-empty-state']");
            const resultContent = document.querySelector("[data-role='interview-result-content']");
            const payload = Object.fromEntries(new FormData(interviewForm).entries());

            formMessage.className = "form-message";
            formMessage.textContent = "正在生成面试题，请稍候...";
            submitButton.disabled = true;

            try {
                const response = await fetch("/api/v1/interview/questions", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify(payload),
                });
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    formMessage.classList.add("is-error");
                    formMessage.textContent = result.message || "生成失败，请稍后重试。";
                    return;
                }

                renderInterviewQuestionResult(result.data);
                emptyState.hidden = true;
                resultContent.hidden = false;
                formMessage.classList.add("is-success");
                formMessage.textContent = "面试题生成完成，可以开始针对性准备了。";
            } catch (error) {
                formMessage.classList.add("is-error");
                formMessage.textContent = "网络请求失败，请确认服务是否正常。";
                console.error("面试题生成请求失败：", error);
            } finally {
                submitButton.disabled = false;
            }
        });
    }

    if (resumeForm) {
        resumeForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const formMessage = resumeForm.querySelector("[data-role='resume-form-message']");
            const submitButton = resumeForm.querySelector("button[type='submit']");
            const emptyState = document.querySelector("[data-role='resume-empty-state']");
            const resultContent = document.querySelector("[data-role='resume-result-content']");
            const formData = new FormData(resumeForm);

            formMessage.className = "form-message";
            formMessage.textContent = "正在上传并分析简历，请稍候...";
            submitButton.disabled = true;

            try {
                const response = await fetch("/api/v1/resume/upload", {
                    method: "POST",
                    body: formData,
                });
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    formMessage.classList.add("is-error");
                    formMessage.textContent = result.message || "分析失败，请稍后重试。";
                    return;
                }

                renderResumeOptimizationResult(result.data);
                emptyState.hidden = true;
                resultContent.hidden = false;
                formMessage.classList.add("is-success");
                formMessage.textContent = "简历分析完成，可以根据建议开始优化了。";
            } catch (error) {
                formMessage.classList.add("is-error");
                formMessage.textContent = "网络请求失败，请确认服务是否正常。";
                console.error("简历分析请求失败：", error);
            } finally {
                submitButton.disabled = false;
            }
        });
    }

    if (fillMockDemoButton) {
        fillMockDemoButton.addEventListener("click", () => {
            const roleName = document.querySelector("#mock-role-name");
            const jdText = document.querySelector("#mock-jd-text");

            if (!roleName || !jdText) {
                return;
            }

            roleName.value = "Python 后端开发实习生";
            jdText.value =
                "岗位职责：参与 Python Web 后端接口开发与维护，熟悉 Flask、MySQL、Redis，具备项目实践经验、问题排查能力和良好沟通能力。";
        });
    }

    if (mockStartForm) {
        mockStartForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const formMessage = mockStartForm.querySelector("[data-role='mock-start-form-message']");
            const submitButton = mockStartForm.querySelector("button[type='submit']");
            const emptyState = document.querySelector("[data-role='mock-empty-state']");
            const sessionContent = document.querySelector("[data-role='mock-session-content']");
            const answerPanel = document.querySelector("[data-role='mock-answer-panel']");
            const reportSection = document.querySelector("[data-role='mock-report-section']");
            const payload = Object.fromEntries(new FormData(mockStartForm).entries());

            formMessage.className = "form-message";
            formMessage.textContent = "正在生成首轮问题，请稍候...";
            submitButton.disabled = true;

            try {
                const response = await fetch("/api/v1/mock-interview/start", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify(payload),
                });
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    formMessage.classList.add("is-error");
                    formMessage.textContent = result.message || "开启模拟面试失败，请稍后重试。";
                    return;
                }

                currentMockSessionId = result.data.session_id;
                renderMockInterviewSession(result.data);
                emptyState.hidden = true;
                sessionContent.hidden = false;
                answerPanel.hidden = false;
                reportSection.hidden = true;
                const answerTextarea = document.querySelector("#mock-answer-text");
                if (answerTextarea) {
                    answerTextarea.value = "";
                    answerTextarea.focus();
                }

                formMessage.classList.add("is-success");
                formMessage.textContent = "模拟面试已开始，先回答右侧展示的第一道问题。";
            } catch (error) {
                formMessage.classList.add("is-error");
                formMessage.textContent = "网络请求失败，请确认服务是否正常。";
                console.error("模拟面试开始请求失败：", error);
            } finally {
                submitButton.disabled = false;
            }
        });
    }

    if (mockReplyForm) {
        mockReplyForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const formMessage = mockReplyForm.querySelector("[data-role='mock-reply-form-message']");
            const submitButton = mockReplyForm.querySelector("button[type='submit']");
            const answerPanel = document.querySelector("[data-role='mock-answer-panel']");
            const answerTextarea = mockReplyForm.querySelector("#mock-answer-text");
            const reportSection = document.querySelector("[data-role='mock-report-section']");

            if (!currentMockSessionId) {
                formMessage.className = "form-message is-error";
                formMessage.textContent = "当前还没有有效的面试会话，请先开始模拟面试。";
                return;
            }

            formMessage.className = "form-message";
            formMessage.textContent = "正在提交回答并等待下一轮追问...";
            submitButton.disabled = true;

            try {
                const response = await fetch("/api/v1/mock-interview/reply", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify({
                        session_id: currentMockSessionId,
                        answer_text: answerTextarea.value,
                    }),
                });
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    formMessage.classList.add("is-error");
                    formMessage.textContent = result.message || "提交回答失败，请稍后重试。";
                    return;
                }

                renderMockInterviewSession(result.data);

                if (result.data.status === "completed") {
                    currentMockReportId = result.data.report_id || currentMockReportId;
                    answerPanel.hidden = true;
                    formMessage.classList.add("is-success");
                    formMessage.textContent = "模拟面试已结束，正在加载最终报告...";
                    reportSection.hidden = false;
                    await loadMockInterviewReport(currentMockSessionId);
                } else {
                    answerTextarea.value = "";
                    answerTextarea.focus();
                    formMessage.classList.add("is-success");
                    formMessage.textContent = "本轮回答已提交，请继续回答下一道追问。";
                }
            } catch (error) {
                formMessage.classList.add("is-error");
                formMessage.textContent = "网络请求失败，请确认服务是否正常。";
                console.error("模拟面试回答请求失败：", error);
            } finally {
                submitButton.disabled = false;
            }
        });
    }

    reportDeleteButtons.forEach((button) => {
        button.addEventListener("click", async () => {
            const reportId = button.dataset.reportId;
            const card = button.closest("[data-report-card]");
            const redirectUrl = button.dataset.redirectUrl;
            const messageNode = card
                ? card.querySelector("[data-role='report-card-message']")
                : document.querySelector("[data-role='report-card-message']");

            if (!reportId) {
                return;
            }

            if (!window.confirm("删除后这份历史报告将无法恢复，确认继续吗？")) {
                return;
            }

            button.disabled = true;
            if (messageNode) {
                messageNode.className = "form-message";
                messageNode.textContent = "正在删除报告...";
            }

            try {
                const response = await fetch(`/api/v1/reports/${reportId}`, {
                    method: "DELETE",
                });
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    if (messageNode) {
                        messageNode.classList.add("is-error");
                        messageNode.textContent = result.message || "删除失败，请稍后重试。";
                    }
                    return;
                }

                if (redirectUrl) {
                    window.location.href = redirectUrl;
                    return;
                }

                if (card) {
                    card.remove();
                }
                updateReportPageAfterDelete(reportPageStateNode);
            } catch (error) {
                if (messageNode) {
                    messageNode.classList.add("is-error");
                    messageNode.textContent = "网络请求失败，请确认服务是否正常。";
                }
                console.error("删除历史报告失败：", error);
            } finally {
                button.disabled = false;
            }
        });
    });

    reportContinueLinks.forEach((link) => {
        link.addEventListener("click", async (event) => {
            event.preventDefault();

            const href = link.getAttribute("href");
            const card = link.closest("[data-report-card]");
            const messageNode = card ? card.querySelector("[data-role='report-card-message']") : null;

            if (!href) {
                return;
            }

            if (messageNode) {
                messageNode.className = "form-message";
                messageNode.textContent = "正在准备继续使用入口...";
            }

            try {
                const response = await fetch(href);
                const result = await response.json();

                if (!response.ok || result.code !== 0) {
                    if (messageNode) {
                        messageNode.classList.add("is-error");
                        messageNode.textContent = result.message || "获取报告详情失败。";
                    }
                    return;
                }

                const continueUrl = result.data.continue_url || "/dashboard/";
                window.location.href = continueUrl;
            } catch (error) {
                if (messageNode) {
                    messageNode.classList.add("is-error");
                    messageNode.textContent = "网络请求失败，请确认服务是否正常。";
                }
                console.error("获取继续使用入口失败：", error);
            }
        });
    });

    copyResultButtons.forEach((button) => {
        button.addEventListener("click", async () => {
            const resultText = buildCurrentPageResultText();
            if (!resultText) {
                window.alert("当前页面还没有可复制的结果。");
                return;
            }

            try {
                await navigator.clipboard.writeText(resultText);
                button.textContent = "已复制";
                window.setTimeout(() => {
                    button.textContent = "复制结果";
                }, 1500);
            } catch (error) {
                window.alert("复制失败，请稍后重试。");
                console.error("复制结果失败：", error);
            }
        });
    });

    shareResultButtons.forEach((button) => {
        button.addEventListener("click", async () => {
            const shareUrl = window.location.href;
            const shareText = buildCurrentPageResultText();

            if (!shareText) {
                window.alert("当前页面还没有可分享的结果。");
                return;
            }

            if (navigator.share) {
                try {
                    await navigator.share({
                        title: document.title,
                        text: shareText.slice(0, 300),
                        url: shareUrl,
                    });
                    return;
                } catch (error) {
                    console.error("系统分享失败，改为复制链接：", error);
                }
            }

            try {
                await navigator.clipboard.writeText(shareUrl);
                button.textContent = "链接已复制";
                window.setTimeout(() => {
                    button.textContent = "分享结果";
                }, 1500);
            } catch (error) {
                window.alert("分享失败，请稍后重试。");
                console.error("复制分享链接失败：", error);
            }
        });
    });
});

function renderJdAnalysisResult(data) {
    const summaryNode = document.querySelector("[data-role='jd-summary']");
    const sourceNoteNode = document.querySelector("[data-role='jd-source-note']");
    const coreSkillsNode = document.querySelector("[data-role='jd-core-skills']");
    const interviewFocusNode = document.querySelector("[data-role='jd-interview-focus']");
    const learningPathNode = document.querySelector("[data-role='jd-learning-path']");
    const skillPriorityNode = document.querySelector("[data-role='jd-skill-priority']");

    summaryNode.textContent = data.summary || "暂无总结";
    sourceNoteNode.textContent = buildJdSourceNote(data.meta || {});
    updateExportLink("[data-role='jd-export-toolbar']", "[data-role='jd-export-link']", data.report_id);

    coreSkillsNode.innerHTML = (data.core_skills || [])
        .map((skill) => `<span class="jd-tag">${escapeHtml(skill)}</span>`)
        .join("");

    interviewFocusNode.innerHTML = (data.interview_focus || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>${escapeHtml(item.topic || "未命名重点")}</strong>
                    <span>${escapeHtml(item.reason || "暂无说明")}</span>
                </div>
            `
        )
        .join("");

    learningPathNode.innerHTML = (data.learning_path || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>${escapeHtml(item.stage || "未命名阶段")}｜${escapeHtml(item.goal || "暂无目标")}</strong>
                    <span>${escapeHtml((item.tasks || []).join("；") || "暂无任务")}</span>
                </div>
            `
        )
        .join("");

    skillPriorityNode.innerHTML = (data.skill_priority || [])
        .map((item) => {
            const priority = (item.priority || "低").toLowerCase();
            const priorityClass =
                priority === "高"
                    ? "jd-priority-badge jd-priority-badge--high"
                    : priority === "中"
                      ? "jd-priority-badge jd-priority-badge--medium"
                      : "jd-priority-badge jd-priority-badge--low";

            return `
                <div class="jd-priority-item">
                    <div class="jd-priority-head">
                        <strong>${escapeHtml(item.skill || "未命名技能")}</strong>
                        <span class="${priorityClass}">${escapeHtml(item.priority || "低")}</span>
                    </div>
                    <span>${escapeHtml(item.reason || "暂无说明")}</span>
                </div>
            `;
        })
        .join("");
}

function escapeHtml(value) {
    return String(value)
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;")
        .replaceAll("'", "&#39;");
}

function buildJdSourceNote(meta) {
    if (meta.source === "deepseek") {
        return `当前结果由 DeepSeek 实时生成，使用模型：${meta.model || "未知模型"}。`;
    }

    if (meta.source === "openai-compatible") {
        return `当前结果由兼容 OpenAI 的模型生成，使用模型：${meta.model || "未知模型"}。`;
    }

    return "当前结果来自本地兜底分析。通常表示你尚未配置 API Key，或远程 AI 请求失败。";
}

function renderIntroGenerationResult(data) {
    const summaryNode = document.querySelector("[data-role='intro-summary']");
    const sourceNoteNode = document.querySelector("[data-role='intro-source-note']");
    const intro30sNode = document.querySelector("[data-role='intro-30s']");
    const intro1mNode = document.querySelector("[data-role='intro-1m']");
    const intro3mNode = document.querySelector("[data-role='intro-3m']");
    const speakingTipsNode = document.querySelector("[data-role='intro-speaking-tips']");
    const highlightKeywordsNode = document.querySelector("[data-role='intro-highlight-keywords']");

    summaryNode.textContent = data.summary || "暂无总结";
    sourceNoteNode.textContent = buildJdSourceNote(data.meta || {});
    updateExportLink("[data-role='intro-export-toolbar']", "[data-role='intro-export-link']", data.report_id);
    intro30sNode.textContent = data.intro_30s || "暂无内容";
    intro1mNode.textContent = data.intro_1m || "暂无内容";
    intro3mNode.textContent = data.intro_3m || "暂无内容";

    speakingTipsNode.innerHTML = (data.speaking_tips || [])
        .map(
            (tip) => `
                <div class="jd-stack-item">
                    <strong>表达建议</strong>
                    <span>${escapeHtml(tip)}</span>
                </div>
            `
        )
        .join("");

    highlightKeywordsNode.innerHTML = (data.highlight_keywords || [])
        .map((keyword) => `<span class="jd-tag">${escapeHtml(keyword)}</span>`)
        .join("");
}

function renderInterviewQuestionResult(data) {
    const summaryNode = document.querySelector("[data-role='interview-summary']");
    const sourceNoteNode = document.querySelector("[data-role='interview-source-note']");
    const roleLabelNode = document.querySelector("[data-role='interview-role-label']");
    const groupsNode = document.querySelector("[data-role='interview-groups']");
    const prepTipsNode = document.querySelector("[data-role='interview-prep-tips']");

    summaryNode.textContent = data.summary || "暂无总结";
    sourceNoteNode.textContent = buildJdSourceNote(data.meta || {});
    updateExportLink("[data-role='interview-export-toolbar']", "[data-role='interview-export-link']", data.report_id);
    roleLabelNode.textContent = data.role_name || "未命名岗位";

    groupsNode.innerHTML = (data.question_groups || [])
        .map(
            (group) => `
                <div class="interview-group-card">
                    <h4>${escapeHtml(group.category || "未命名分类")}</h4>
                    <div class="interview-question-list">
                        ${(group.questions || [])
                            .map(
                                (item) => `
                                    <div class="interview-question-item">
                                        <strong>题目：${escapeHtml(item.question || "暂无题目")}</strong>
                                        <p><strong>标准答案：</strong>${escapeHtml(item.answer || "暂无答案")}</p>
                                        <p><strong>面试官追问：</strong>${escapeHtml(item.follow_up || "暂无追问")}</p>
                                    </div>
                                `
                            )
                            .join("")}
                    </div>
                </div>
            `
        )
        .join("");

    prepTipsNode.innerHTML = (data.prep_tips || [])
        .map(
            (tip) => `
                <div class="jd-stack-item">
                    <strong>准备建议</strong>
                    <span>${escapeHtml(tip)}</span>
                </div>
            `
        )
        .join("");
}

function renderResumeOptimizationResult(data) {
    const scoreNode = document.querySelector("[data-role='resume-score']");
    const summaryNode = document.querySelector("[data-role='resume-summary']");
    const sourceNoteNode = document.querySelector("[data-role='resume-source-note']");
    const previewNode = document.querySelector("[data-role='resume-preview']");
    const issuesNode = document.querySelector("[data-role='resume-issues']");
    const suggestionsNode = document.querySelector("[data-role='resume-suggestions']");
    const optimizedProjectsNode = document.querySelector("[data-role='resume-optimized-projects']");

    scoreNode.textContent = `当前简历评分：${escapeHtml(data.score || 0)} / 100`;
    summaryNode.textContent = data.summary || "暂无总结";
    sourceNoteNode.textContent = buildJdSourceNote(data.meta || {});
    updateExportLink("[data-role='resume-export-toolbar']", "[data-role='resume-export-link']", data.report_id);
    previewNode.textContent = data.resume_text_preview || "暂无预览";

    issuesNode.innerHTML = (data.issues || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>${escapeHtml(item.title || "未命名问题")}</strong>
                    <span>${escapeHtml(item.detail || "暂无说明")}</span>
                </div>
            `
        )
        .join("");

    suggestionsNode.innerHTML = (data.suggestions || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>优化建议</strong>
                    <span>${escapeHtml(item)}</span>
                </div>
            `
        )
        .join("");

    optimizedProjectsNode.innerHTML = (data.optimized_project_descriptions || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>${escapeHtml(item.original_hint || "原项目描述")}</strong>
                    <span>${escapeHtml(item.optimized_version || "暂无改写内容")}</span>
                </div>
            `
        )
        .join("");
}

function renderMockInterviewSession(data) {
    const statusNode = document.querySelector("[data-role='mock-session-status']");
    const tipNode = document.querySelector("[data-role='mock-session-tip']");
    const chatListNode = document.querySelector("[data-role='mock-chat-list']");

    statusNode.textContent = `当前进度：第 ${escapeHtml(data.current_round || 1)} / ${escapeHtml(data.max_rounds || 3)} 轮`;
    tipNode.textContent =
        data.status === "completed"
            ? "本场模拟面试已经结束，下面会展示最终评估报告。"
            : data.question_intent || data.warmup_tip || data.evaluation_hint || "请尽量像真实面试一样完整回答。";

    chatListNode.innerHTML = (data.conversation || [])
        .map((item) => {
            const roleLabel = item.role === "interviewer" ? "面试官" : "你";
            const roleClass =
                item.role === "interviewer" ? "mock-chat-item mock-chat-item--interviewer" : "mock-chat-item mock-chat-item--candidate";

            return `
                <div class="${roleClass}">
                    <div class="mock-chat-head">
                        <strong>${escapeHtml(roleLabel)}</strong>
                        <span>第 ${escapeHtml(item.round || "-")} 轮</span>
                    </div>
                    <p>${escapeHtml(item.content || "")}</p>
                </div>
            `;
        })
        .join("");
}

async function loadMockInterviewReport(sessionId) {
    const response = await fetch(`/api/v1/mock-interview/report/${sessionId}`);
    const result = await response.json();

    if (!response.ok || result.code !== 0) {
        const reportSection = document.querySelector("[data-role='mock-report-section']");
        if (reportSection) {
            reportSection.hidden = true;
        }
        throw new Error(result.message || "模拟面试报告加载失败");
    }

    renderMockInterviewReport(result.data);
}

function renderMockInterviewReport(data) {
    const professionalScoreNode = document.querySelector("[data-role='mock-professional-score']");
    const communicationScoreNode = document.querySelector("[data-role='mock-communication-score']");
    const overallScoreNode = document.querySelector("[data-role='mock-overall-score']");
    const summaryNode = document.querySelector("[data-role='mock-summary']");
    const sourceNoteNode = document.querySelector("[data-role='mock-source-note']");
    const strengthsNode = document.querySelector("[data-role='mock-strengths']");
    const weaknessesNode = document.querySelector("[data-role='mock-weaknesses']");
    const suggestionsNode = document.querySelector("[data-role='mock-suggestions']");

    professionalScoreNode.textContent = `${escapeHtml(data.professional_score || 0)} / 100`;
    communicationScoreNode.textContent = `${escapeHtml(data.communication_score || 0)} / 100`;
    overallScoreNode.textContent = `${escapeHtml(data.overall_score || 0)} / 100`;
    summaryNode.textContent = data.summary || "暂无总结";
    sourceNoteNode.textContent = buildJdSourceNote(data.meta || {});
    updateExportLink("[data-role='mock-export-toolbar']", "[data-role='mock-export-link']", currentMockReportId);

    strengthsNode.innerHTML = (data.strengths || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>优势亮点</strong>
                    <span>${escapeHtml(item)}</span>
                </div>
            `
        )
        .join("");

    weaknessesNode.innerHTML = (data.weaknesses || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>待提升点</strong>
                    <span>${escapeHtml(item)}</span>
                </div>
            `
        )
        .join("");

    suggestionsNode.innerHTML = (data.suggestions || [])
        .map(
            (item) => `
                <div class="jd-stack-item">
                    <strong>改进建议</strong>
                    <span>${escapeHtml(item)}</span>
                </div>
            `
        )
        .join("");
}

function updateExportLink(toolbarSelector, linkSelector, reportId) {
    const toolbar = document.querySelector(toolbarSelector);
    const link = document.querySelector(linkSelector);
    const pdfLink = toolbar ? toolbar.querySelector("[data-role='export-pdf-link']") : null;

    if (!toolbar || !link) {
        return;
    }

    if (!reportId) {
        toolbar.hidden = true;
        link.setAttribute("href", "#");
        if (pdfLink) {
            pdfLink.setAttribute("href", "#");
        }
        return;
    }

    link.setAttribute("href", `/api/v1/reports/${reportId}/export`);
    if (pdfLink) {
        pdfLink.setAttribute("href", `/api/v1/reports/${reportId}/export/pdf`);
    }
    toolbar.hidden = false;
}

function updateReportPageAfterDelete(reportPageStateNode) {
    if (!reportPageStateNode) {
        return;
    }

    const listNode = document.querySelector("[data-role='report-list']");
    const summaryTotalNode = document.querySelector("[data-role='report-total-count']");
    const currentPageNode = document.querySelector("[data-role='report-current-page']");
    const currentPageInlineNode = document.querySelector("[data-role='report-current-page-inline']");
    const totalPagesNode = document.querySelector("[data-role='report-total-pages']");
    const paginationBar = document.querySelector("[data-role='report-pagination-bar']");
    const emptyState = document.querySelector("[data-role='report-empty-state']");
    const emptyStateTemplate = document.querySelector("[data-role='report-empty-state-template']");

    const currentTotal = Number(reportPageStateNode.dataset.total || "0");
    const currentPage = Number(reportPageStateNode.dataset.currentPage || "1");
    const currentTotalPages = Number(reportPageStateNode.dataset.totalPages || "1");
    const nextTotal = Math.max(0, currentTotal - 1);
    const nextTotalPages = Math.max(1, Math.ceil(nextTotal / 8));

    reportPageStateNode.dataset.total = String(nextTotal);
    reportPageStateNode.dataset.totalPages = String(nextTotalPages);

    if (summaryTotalNode) {
        summaryTotalNode.textContent = String(nextTotal);
    }
    if (totalPagesNode) {
        totalPagesNode.textContent = String(nextTotalPages);
    }

    const remainingCards = listNode ? listNode.querySelectorAll("[data-report-card]").length : 0;

    if (remainingCards === 0) {
        if (currentPage > 1) {
            const url = new URL(window.location.href);
            url.searchParams.set("page", String(Math.max(1, currentPage - 1)));
            window.location.href = url.toString();
            return;
        }

        if (listNode) {
            listNode.remove();
        }
        if (paginationBar) {
            paginationBar.remove();
        }
        if (!emptyState && emptyStateTemplate) {
            const templateContent = emptyStateTemplate.content.cloneNode(true);
            const panelCard = reportPageStateNode.closest(".workspace-main")?.querySelector(".workspace-panel-card");
            if (panelCard) {
                panelCard.appendChild(templateContent);
            }
        }
    } else {
        if (currentPageNode) {
            currentPageNode.textContent = String(currentPage);
        }
        if (currentPageInlineNode) {
            currentPageInlineNode.textContent = String(currentPage);
        }
    }
}

function buildCurrentPageResultText() {
    const reportDetailPage = document.querySelector(".report-detail-sections");
    if (reportDetailPage) {
        const title = document.querySelector(".workspace-topbar h1")?.textContent?.trim() || "AI求职助手报告";
        const summary = document.querySelector(".workspace-topbar p")?.textContent?.trim() || "";
        const sections = Array.from(document.querySelectorAll(".report-detail-section"))
            .map((section) => {
                const heading = section.querySelector("h3")?.textContent?.trim() || "";
                const content = section.innerText.replace(heading, "").trim();
                return `${heading}\n${content}`;
            })
            .join("\n\n");

        return [title, summary, sections].filter(Boolean).join("\n\n");
    }

    const resultCard = document.querySelector(".jd-result-content:not([hidden])");
    if (!resultCard) {
        return "";
    }

    const sections = Array.from(resultCard.querySelectorAll(".jd-result-section"))
        .map((section) => {
            const heading = section.querySelector("h3")?.textContent?.trim() || "";
            const content = section.innerText.replace(heading, "").trim();
            return `${heading}\n${content}`;
        })
        .join("\n\n");

    return sections.trim();
}
