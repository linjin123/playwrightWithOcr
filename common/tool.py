#已调试完，可以基本完美适配识别弹窗
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import allure
from playwright.sync_api import expect
from playwright.sync_api import Page, sync_playwright

class Tools:

  def capture_baseline(
          page: Page,
          grid: int = 24,
          var_name: str = "__base"
  ):
    _JS_CAPTURE_BASELINE = r"""
      ({ G, varName}) => {
        const vw = innerWidth, vh = innerHeight, out = [];
        for (let i = 1; i < G; i++) for (let j = 1; j < G; j++)
          out.push(document.elementFromPoint(vw * i / G, vh * j / G));
        window[varName] = out;
      }
      """
    """
    采样页面视口 grid×grid 网格点上的元素，作为“基准”。

    对应原始 JS：
        window.__base = (() => { ... elementFromPoint ... })();
        console.log('基准已存，现在手动触发弹窗');

    :param page:      Playwright 的 Page 对象（sync / async 均可用，见文末说明）
    :param grid:      网格数，原代码是 24
    :param var_name:  在 window 上保存原始节点的变量名，默认 "__base"
    :param describe:  True 返回元素描述列表；False 只返回采样点数量
    :return:          元素描述列表（可序列化）或采样点数量
    """
    # 等待整个页面（包括图片、样式表等所有资源）加载完毕
    page.wait_for_load_state(state='networkidle')
    page.evaluate(
      _JS_CAPTURE_BASELINE,
      {"G": grid, "varName": var_name},
    )
    # print("基准已存，现在手动触发弹窗")


  def diff_with_baseline(
            page: Page,
            grid: int = 24,
            var_name: str = "__base",
    ) -> "popup_selector":
    # 可选：弹窗出现后，对比基准找出“被新元素遮挡”的采样点 / 弹窗元素
    _JS_DIFF = r"""
      ({ G, baseVar }) => {
        const vw = innerWidth, vh = innerHeight, base = window.__base;
        if (!base) return console.warn('先跑第一步存基准');

        // ---- 1. 采样 + 差分 ----
        const changed = []; let k = 0;
        for (let i = 1; i < G; i++) for (let j = 1; j < G; j++) {
          const el = document.elementFromPoint(vw * i / G, vh * j / G);
          if (el !== base[k]) changed.push({ x: vw * i / G, y: vh * j / G, el });
          k++;
        }
        const ratio = changed.length / k;

        // ---- 2. 祖先链计数 ----
        const freq = new Map();
        for (const c of changed) {
          let cur = c.el;
          let depth = 0;
          while (cur && cur !== document.body && cur !== document.documentElement && depth < 10) {
            freq.set(cur, (freq.get(cur) || 0) + 1);
            cur = cur.parentElement;
            depth++;
          }
        }

        // ---- 3. 筛选候选 ----
        let candidates = [];

        for (const [el, hits] of freq.entries()) {
          if (!el.getBoundingClientRect) continue;
          const r = el.getBoundingClientRect();
          if (r.width < 10 || r.height < 10) continue; // 排除极小节点
      
          const cover = (r.width * r.height) / (vw * vh);
          const cls = el.className ? el.className.toString() : '';
          const tagName = el.tagName.toLowerCase();
          
          // 排除明显不是弹窗的全屏根节点
          if (cover > 0.99 || tagName === 'body' || tagName === 'html') continue;
      
          // 获取计算样式（适度牺牲一点点性能换取极度准确）
          const style = window.getComputedStyle(el);
          const zIndex = parseInt(style.zIndex) || 0;
          const position = style.position;
      
          // ======== 核心打分逻辑 ========
          let score = hits; // 基础分：命中的网格点数
          
          
          // 2. 层级与定位特征 (悬浮元素的标配)
          // if (zIndex > 50) score += 300;
          // if (position === 'fixed' || position === 'absolute') score += 200;
          
          // 3. 面积特征 (全屏遮罩或大面积弹窗)
          if (cover > 0.8) score += 100;
          // 4. 惩罚项：左侧固定导航栏 (贴左边且很高)
          const cx = r.left + r.width / 2;
          if (cx < vw * 0.2 && r.height > vh * 0.8) {
              score -= 1000;
          }
      
      
          candidates.push({ el, hits, cover, score, cls, r });
        }
        // 按得分从高到低排序
        candidates.sort((a, b) => b.score - a.score);
        
        let bestCandidate = candidates[0];
        let dialog = bestCandidate ? bestCandidate.el : null;
      
      
      
        const mask = candidates.find(c => c.cover >= 0.9 && c.score > 0)?.el || null;
        const isModal = !!dialog;
      
        // ---- 5. 输出结果 ----
        console.log(`变化率 ${changed.length}/${k} = ${(ratio * 100).toFixed(1)}%`);
        console.table(candidates.slice(0, 8).map(c => ({
          el: (c.cls || c.el.tagName).toString().slice(0, 40),
          hits: c.hits,
          cover: +c.cover.toFixed(2),
          score: c.score,
        })));
        
        //console.log('mask  :', mask);
        //console.log('dialog:', dialog);
        //console.log('isModal:', isModal);

        //window.__diff2 = { changed, candidates, mask, dialog, ratio, isModal };

        if (!dialog) return null;
        const dialogInfo = {
            tag: dialog.tagName,
            id: dialog.id,
            class: dialog.className, // 重点看这个
            dropdown_options: []
        };
        
        const uniqueId = 'pw-popup-' + Date.now();
        dialog.setAttribute('data-pw-popup-id', uniqueId);
        
        const selectedTexts = [];
        document.querySelectorAll('.el-select-dropdown__item').forEach(item => {
            // 1. 判断元素是否可见（排除历史遗留的隐藏节点）
            if (item.offsetParent !== null) {
                // 2. 提取文本（截图里文字在 span 里，但 innerText 会自动穿透提取）
                const text = item.innerText.trim();
                if (text) {
                    dialogInfo.dropdown_options.push(text);
                }
            }
        });
        console.log("=== 弹窗关键信息 ===", JSON.stringify(dialogInfo, null, 2));
        
        // 返回一个标准的 CSS 选择器字符串
        return `[data-pw-popup-id="${uniqueId}"]`;
        
      }
      """
    # 等待整个页面（包括图片、样式表等所有资源）加载完毕
    page.wait_for_load_state(state='load')

    # 👇 加这几行：监听浏览器的 console 输出
    # def handle_console(msg):
    #   if "弹窗关键信息" in msg.text:
    #     print(f"【接收到控制台消息】: {msg.location}")
    #     print(f"弹窗关键信息: {msg.text}")
    # page.on("console", handle_console)

    cssSelector = page.evaluate(_JS_DIFF, {"G": grid, "baseVar": var_name})
    # print(f"popup_selector1:{cssSelector}")
    return cssSelector

  def exactExpect(page: Page,assertMessage):
    # 等待最后一行加载完成
    page.get_by_role("row").filter(has=page.get_by_role("cell").or_(page.get_by_role("gridcell"))).last.wait_for(
      state="visible", timeout=10000)
    # 锁定包含目标文本的行const
    targetRowCount = page.get_by_role("row").filter(has=page.get_by_role("cell").or_(page.get_by_role("gridcell"))).filter(has_text=assertMessage).count()
    if targetRowCount == 0:
      raise AssertionError(f"断言失败：查询结果中未找到包含 '{assertMessage}' 的行。")
    elif targetRowCount > 1:
      raise AssertionError(f"断言失败：查询结果不唯一！包含 '{assertMessage}' 的行有 {targetRowCount} 条。")


  def fuzzyExpect(page: Page,assertMessage):
    #等待最后一行加载完成
    page.get_by_role("row").filter(has=page.get_by_role("cell").or_(page.get_by_role("gridcell"))).last.wait_for(state="visible", timeout=10000)
    # 锁定包含目标文本的行const
    targetRowCount = page.get_by_role("row").filter(has=page.get_by_role("cell").or_(page.get_by_role("gridcell"))).filter(has_text=assertMessage).count()
    if targetRowCount == 0:
      raise AssertionError(f"断言失败：查询结果中未找到包含 '{assertMessage}' 的行。")
    elif targetRowCount == 1:
      raise AssertionError(f"断言失败：查询结果没有多行！包含 '{assertMessage}' 的行有 {targetRowCount} 条。")
    Tools._save_verify_screenshot(page,f"verifyMessage_{assertMessage}")

  def inputWithoutExplain(page: Page,text,inputData,popup_selector=None,isPopupAction=False):
    if isPopupAction:
      state = {"container": None}
      # print(f'popup_selector1:{self.state["container"]}')
      Tools.capture_baseline(page)  # 前
      popup = page.locator(popup_selector)
      popup.get_by_role('textbox', name=text).fill(inputData)
      state["container"] = Tools.diff_with_baseline(page)
      Tools._save_inputData_screenshot(page,f"inputName_{text}")
    else:
      popup = page.locator(popup_selector)
      popup.get_by_role('textbox', name=text).fill(inputData)
      Tools._save_inputData_screenshot(page, f"inputName_{text}")
  def select(page: Page,optionName,selectName,popup_selector=None):
    popup = page.locator(popup_selector)
    # time.sleep(10)
    # popup.get_by_role('option', name=selectName).last.click()
    popup.get_by_text(selectName).click()
    Tools._save_inputData_screenshot(page, f"optionName_{optionName}")

  def clickSearchResultRow(page: Page,clickText,col_name):
    # Tools.wait_for_loading_gone(page)
    rows = page.get_by_role("row").filter(has=page.get_by_role("cell").or_(page.get_by_role("gridcell")))
    # 等待最后一行加载完成
    rows.last.wait_for(state="visible", timeout=10000)
    # 锁定包含目标文本的行const
    headers = page.get_by_role("columnheader")
    target_col_index = -1

    for i in range(headers.count()):
      # 兼容有些组件库表头文本带空格或换行的情况
      header_text = headers.nth(i).inner_text().strip()
      if col_name in header_text:
        target_col_index = i
        break

    if target_col_index == -1:
      raise ValueError(f"❌ 未能在表头中找到列名：'{col_name}'")
    actual_value = rows.first.get_by_role("cell").or_(
      rows.first.get_by_role("gridcell")
    ).nth(target_col_index).inner_text().strip()
    if rows.count() == 1:
      if actual_value == clickText:
        page.get_by_role('row').last.click()
        Tools._save_verify_screenshot(page, clickText)
    else:
      all_rows_text = page.get_by_role('row').all_inner_texts()
      Tools._save_verify_screenshot(page, clickText)
      raise AssertionError(f"断言失败：查询结果{all_rows_text}中未找到包含 '{clickText}' 的行。")


  def clickRow(page: Page,clickText):
    # 锁定包含目标文本的行const
    page.get_by_role('row').filter(has_text=re.compile(rf"^{clickText}$")).first.click()
    Tools._save_verify_screenshot(page,f"clickText_{clickText}")
  def click_by_text_for_scroll(page: Page, text, popup_selector=None, timeout=10, wait_before=0.5):
    """使用 OCR 点击包含特定文本的元素（无文本图标亦可通过图标特征文字辅助）,popup_selector为弹窗div属性"""
    # 等待页面稳定，networkidle 要求至少 500 毫秒内没有任何网络连接
    page.wait_for_load_state('networkidle')
    # 等待整个页面（包括图片、样式表等所有资源）加载完毕
    # self.page.wait_for_load_state(state='load')
    time.sleep(wait_before)
    # 需要获取当前url
    # boxes = self._get_ocr_boxes_with_cache_for_scroll(popup_selector=popup_selector, force_refresh=False)
    #
    #
    # #在获取的文本内容画提取框，调试获取的文本
    # # self.screenshot(boxes,img_bgr,config.SCREENSHOTS_PATH)
    # image = self.page.screenshot(full_page=False)
    # img = cv2.imdecode(np.frombuffer(image, np.uint8), cv2.IMREAD_COLOR)
    # center = self.ocr.find_text_center(boxes, text,img)
    # print(f'识别文本：{text}，坐标：{center}')
    # # 点击按钮
    # self._clickCenter(center, text)

    if popup_selector:
      popup = page.locator(popup_selector).locator(f"text={text}")
      popup.scroll_into_view_if_needed()

      Tools._save_scroll_screenshot(page,popup, f"scrollclick_{text}")
      popup.click()
    else:
      dialogs = page.get_by_role("dialog").locator("visible=true")

      scope = page  # 默认作用域为整个页面

      if dialogs.count() > 0:
        # 2. 如果传了标题，通过标题精准锁定；没传就默认取最上层（最后弹出的）那个弹窗
        # if dialog_title:
        #   # 使用 filter 和 has_text 精准匹配包含该标题的弹窗
        #   scope = dialogs.filter(has_text=dialog_title).last
        #   print(f"✅ 检测到弹窗，已在标题为 '{dialog_title}' 的弹窗内部操作。")
        # else:
        scope = dialogs.last


      # 3. 在对应的作用域内查找目标元素
      # 强烈建议使用 exact=True 进行精确匹配，并用 .first 防止匹配到多个
      target = scope.get_by_text(text, exact=True).first

      # 4. 滚动到目标位置
      # Playwright 会自动判断：如果目标在弹窗内部，它会滚动弹窗的滚动条；如果在全局，则滚动网页滚动条。
      target.scroll_into_view_if_needed()

      # 5. 高亮并点击（高亮方便肉眼调试）
      target.highlight()
      target.click()

      # popup = page.locator(f"text={text}")
      # popup.scroll_into_view_if_needed()
      # Tools._save_scroll_screenshot(page,popup, f"scrollclick_{text}")
      # popup.click()

  @staticmethod
  def _save_scroll_screenshot(page: Page, popup, step_name):
    page.wait_for_load_state('networkidle')
    # timestamp = time.strftime("%Y%m%d_%H%M%S")
    # filename = self.screenshot_dir / f"{step_name}_{timestamp}.png"
    png = popup.screenshot(animations="disabled")
    allure.attach(
      png,
      name=step_name,
      attachment_type=allure.attachment_type.PNG,
    )
  @staticmethod
  def _save_verify_screenshot(page: Page, step_name):
    page.wait_for_load_state('networkidle')
    # 保存本地调试用
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = Path("screenshots") / f"{step_name}_{timestamp}.png"
    png = page.screenshot(path=filename,animations="disabled")
    allure.attach(
      png,
      name=step_name,
      attachment_type=allure.attachment_type.PNG,
    )

  @staticmethod
  def _save_inputData_screenshot(page: Page, step_name):
    page.wait_for_load_state('networkidle')
    png = page.screenshot(animations="disabled")
    allure.attach(
      png,
      name=step_name,
      attachment_type=allure.attachment_type.PNG,
    )

  @staticmethod
  def wait_for_loading_gone(page: Page, timeout: int = 10000):
    """不依赖特定 CSS 类的通用等待遮罩消失"""
    js_code = """
    () => {
        // 找出页面上所有 position 为 fixed 或 absolute，且面积比较大的元素
        const elements = Array.from(document.querySelectorAll('div, section, main'));
        const loadingElement = elements.find(el => {
            const style = window.getComputedStyle(el);
            // 判断标准：有层级(z-index)、覆盖全屏或大半屏、且透明度或背景色暗示是遮罩
            const isOverlay = (style.position === 'fixed' || style.position === 'absolute') && 
                               (parseInt(style.zIndex) > 10) &&
                               (el.clientWidth > window.innerWidth * 0.5) &&
                               (el.clientHeight > window.innerHeight * 0.5);
            // 它必须可见
            return isOverlay && style.display !== 'none' && style.visibility !== 'hidden' && style.opacity !== '0';
        });
        return loadingElement ? true : false;
    }
    """
    # 轮询等待，直到页面上找不到大面积的遮罩层
    start_time = time.time()
    while time.time() - start_time < (timeout / 1000):
      if not page.evaluate(js_code):
        return
      time.sleep(0.2)
  # if __name__ == "__main__":
#   with sync_playwright() as p:
#     browser = p.chromium.launch(headless=False)
#     page = browser.new_page(viewport={"width": 1280, "height": 800})
#
#     page.goto("https://tieba.baidu.com/", wait_until="domcontentloaded")
#     capture_baseline(page)
