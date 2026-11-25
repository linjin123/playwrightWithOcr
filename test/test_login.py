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
    browser.click_by_text("请输入SN号", "text", isPopupAction=False, force_refresh=False)
    browser.page.keyboard.type("031221703680200000000016")
    browser.click_by_text("查询", "text", isPopupAction=False, force_refresh=False)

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

def test_1_test(page):
    browser = BasePage(page)
    browser.navigate(url='https://10.235.2.96:31080/')
    browser.click_by_icon(iconName='一级目录按钮', templatePath=f"{config.TEMPLATE_PATH}/一级目录按钮.png", mark='icon', isPopupAction=True, force_refresh=False)


