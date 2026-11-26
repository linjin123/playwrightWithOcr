import time

from common.base import BasePage
from config import config

def test_终端管理查询(page):
    browser = BasePage(page)
    browser.navigate("https://10.235.2.96:31080/")
    # page.wait_for_timeout(5000)
    # Tools.capture_baseline(page)

    browser.click_by_icon("一级目录按钮",f"{config.TEMPLATE_PATH}/一级目录按钮.png","icon",isPopupAction=True,force_refresh=False)
    browser.click_by_text_for_scroll("智能运维")
    # browser.page.get_by_text("任务中心", exact=True).click()
    browser.click_by_text("终端管理","text",isPopupAction=False,force_refresh=False)
    browser.click_by_text("请输入物联标识码","text",isPopupAction=False,force_refresh=False)
    browser.page.keyboard.type("031221703680200000000016")
    browser.click_by_text("查询","text",isPopupAction=False,force_refresh=False)

def test_终端管理详情文件(page):
    browser = BasePage(page)
    browser.navigate("https://10.235.2.96:31080/")
    # page.wait_for_timeout(5000)
    # Tools.capture_baseline(page)
    browser.click_by_icon("一级目录按钮",f"{config.TEMPLATE_PATH}/一级目录按钮.png","icon",isPopupAction=True,force_refresh=False)
    browser.click_by_text_for_scroll("智能运维")
    # browser.page.get_by_text("任务中心", exact=True).click()
    browser.click_by_text("终端管理","text",isPopupAction=False,force_refresh=False)
    browser.input("请输入物联标识码", "text","031204033540000000000030", isPopupAction=False, force_refresh=False)
    browser.click_by_text("查询","text",isPopupAction=False,force_refresh=False)
    browser.click_by_text("管理详情", "text", isPopupAction=False, force_refresh=False)
    browser.click_by_text("文件", "text", isPopupAction=False, force_refresh=False)

def test_告警查询(page):
    browser = BasePage(page)
    browser.navigate("https://10.235.2.96:31080/")
    # page.wait_for_timeout(5000)
    # Tools.capture_baseline(page)

    browser.click_by_icon("一级目录按钮", f"{config.TEMPLATE_PATH}/一级目录按钮.png", "icon", isPopupAction=True,
                          force_refresh=False)
    browser.click_by_text_for_scroll("智能运维")
    # browser.page.get_by_text("任务中心", exact=True).click()
    browser.click_by_text("告警管理", "text", isPopupAction=False, force_refresh=False)
    browser.click_by_text("高级筛选", "text", isPopupAction=False, force_refresh=False)
    browser.input("请输入SN号", "text", "031221703680200000000016", isPopupAction=False, force_refresh=False)
    browser.click_by_text("查询", "text", isPopupAction=False, force_refresh=False)
    browser.exactExpect("031221703680200000000016")

def test_告警规则查询(page):
    browser = BasePage(page)
    browser.navigate("https://10.235.2.96:31080/")
    # page.wait_for_timeout(5000)
    # Tools.capture_baseline(page)

    browser.click_by_icon("一级目录按钮", f"{config.TEMPLATE_PATH}/一级目录按钮.png", "icon", isPopupAction=True,
                          force_refresh=False)
    browser.click_by_text_for_scroll("智能运维")
    # browser.page.get_by_text("任务中心", exact=True).click()
    browser.click_by_text("告警规则", "text", isPopupAction=False, force_refresh=False)
    browser.click_by_text("高级筛选", "text", isPopupAction=False, force_refresh=False)
    browser.input("请输入规则库名称", "text","faban验证", isPopupAction=False, force_refresh=False)
    browser.click_by_text("查询", "text", isPopupAction=False, force_refresh=False)
    # browser.page.get_by_role('row').filter()
    browser.exactExpect("faban验证")

def test_激活设备(page):
    browser = BasePage(page)
    browser.navigate("https://10.235.2.96:31080/")
    # page.wait_for_timeout(5000)
    # Tools.capture_baseline(page)

    browser.click_by_icon("一级目录按钮", f"{config.TEMPLATE_PATH}/一级目录按钮.png", "icon", isPopupAction=True,
                          force_refresh=False)
    browser.click_by_text_for_scroll("接入调试",isPopupAction=True)
    # browser.page.get_by_text("任务中心", exact=True).click()
    browser.click_by_text("终端准入管理", "text", isPopupAction=False, force_refresh=False)
    browser.input("请输入物联标识码", "text","A159753456852245", isPopupAction=False, force_refresh=False)
    browser.click_by_text("查询", "text", isPopupAction=False, force_refresh=False)
    # browser.page.get_by_role('row').filter()
    browser.click_by_text("激活", "text", isPopupAction=True, force_refresh=True)
    browser.inputWithoutExplain("终端序列号","123456", isPopupAction=False)
    browser.select("请选择接入类型", "激活终端popup","直连终端", isPopupAction=True, force_refresh=False)
    browser.click_by_text("请选择部署节点", "激活终端popup", isPopupAction=True, force_refresh=False)
    browser.input("请输入节点ID", "text","1", isPopupAction=False, force_refresh=False)
    browser.click_by_text("查询", "选择部署节点popup", isPopupAction=False, force_refresh=False)
    browser.clickRow("1")
    browser.click_by_text("确定", "选择部署节点popup", isPopupAction=False, force_refresh=False)
    browser.select("请选择通信方式", "激活终端popup","以太网(ETH)", isPopupAction=True, force_refresh=False)
    browser.click_by_text("请选择安装位置", "激活终端popup", isPopupAction=True, force_refresh=False)
    browser.page.get_by_role("treeitem", name="中国南方电网优先责任公司").click()
    browser.page.get_by_role("treeitem", name="广东电网公司").click()
    browser.page.get_by_role("treeitem", name="广州供电局").click()
    browser.page.get_by_role("treeitem", name="黄埔供电局").click()
    browser.page.get_by_role("treeitem", name="配电部运行维护六班").click()
    browser.page.get_by_role("treeitem", name="石桥变电站").click()
    browser.click_by_text("石桥变电站/石桥F14", "popup", isPopupAction=False, force_refresh=False)
    browser.click_by_text("确定", "功能位置选择组件popup", isPopupAction=False, force_refresh=False)
    browser.click_by_text("确认", "激活终端popup", isPopupAction=False, force_refresh=False)
    #
    # browser.exactExpect("A159753456852245")
