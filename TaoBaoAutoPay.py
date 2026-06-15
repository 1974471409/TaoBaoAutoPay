from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import datetime
import os

def main():
    print("=== 淘宝抢购脚本 ===")
    
    target_time_str = input("请输入抢购时间（格式：2026-06-15 10:00:00）：")
    try:
        target_time = datetime.datetime.strptime(target_time_str, "%Y-%m-%d %H:%M:%S")
    except:
        print("时间格式错误，使用当前时间+1分钟")
        target_time = datetime.datetime.now() + datetime.timedelta(minutes=0.2)
    
    print(f"目标抢购时间: {target_time}")
    
    options = Options()
    options.add_argument("--start-maximized")
    options.add_experimental_option("detach", True)
    options.add_argument("--disable-blink-features=AutomationControlled")
    
    print("正在打开浏览器...")
    driver_path = os.path.join(os.path.dirname(__file__), "msedgedriver.exe")
    service = Service(driver_path)
    driver = webdriver.Edge(service=service, options=options)
    
    print("正在打开淘宝购物车...")
    driver.get("https://cart.taobao.com/cart.htm")
    
    print("[提示] 请在浏览器中完成登录，然后按回车键继续...")
    input()
    
    print("等待到达抢购时间...")
    while datetime.datetime.now() < target_time:
        remaining = (target_time - datetime.datetime.now()).total_seconds()
        if remaining > 0:
            print(f"剩余时间: {int(remaining)}秒", end="\r")
            time.sleep(0.5)
    
    print("\n开始抢购！")
    
    try:
        print("1. 选择第一个可购买的商品...")
        time.sleep(1)
        
        checkboxes = driver.find_elements(By.CSS_SELECTOR, "input.ant-checkbox-input:not([disabled])")
        print(f"找到 {len(checkboxes)} 个可用的 ant-checkbox-input")
        
        if len(checkboxes) > 1:
            product_cb = checkboxes[1]
            print(f"  跳过全选（索引0），选择第一个商品（索引1）")
            product_cb.click()
            time.sleep(0.5)
            print("  ✓ 已选择商品")
        else:
            driver.execute_script("""
                var cbs = document.querySelectorAll('input.ant-checkbox-input:not([disabled])');
                if(cbs.length > 1) cbs[1].click();
            """)
            time.sleep(0.5)
        
        print("2. 点击结算按钮...")
        checkout = None
        
        try:
            checkout = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn--QDjHtErD"))
            )
        except:
            checkout_selectors = [
                (By.ID, "J_Go"),
                (By.CSS_SELECTOR, ".submit-btn"),
                (By.XPATH, "//button[contains(text(), '结算')]"),
            ]
            for selector in checkout_selectors:
                try:
                    checkout = WebDriverWait(driver, 2).until(EC.element_to_be_clickable(selector))
                    break
                except:
                    continue
        
        if checkout:
            checkout.click()
        else:
            driver.execute_script("document.querySelector('#J_Go')?.click()")
        time.sleep(3)
        
        print("3. 提交订单...")
        submit = None
        
        submit_selectors = [
            (By.ID, "submitOrder_1"),
            (By.XPATH, "//button[contains(text(), '提交订单')]"),
            (By.CSS_SELECTOR, ".go-buy-wrap .go-btn"),
        ]
        
        for selector in submit_selectors:
            try:
                submit = WebDriverWait(driver, 3).until(EC.element_to_be_clickable(selector))
                break
            except:
                continue
        
        if submit:
            submit.click()
        else:
            driver.execute_script("document.querySelector('#submitOrder_1')?.click()")
        time.sleep(3)
        
        print("4. 取消免密支付...")
        driver.execute_script("""
            var wrappers = document.querySelectorAll('.ant-checkbox-wrapper');
            for(var i=0; i<wrappers.length; i++) {
                var text = wrappers[i].textContent || '';
                if(text.includes('免密支付') || text.includes('自动扣款')) {
                    var cb = wrappers[i].querySelector('input[type="checkbox"]');
                    if(cb && cb.checked) {
                        cb.click();
                        console.log('已取消免密支付');
                        break;
                    }
                }
            }
        """)
        time.sleep(1)
        
        print("5. 点击立即支付...")
        pay_button = None
        
        try:
            pay_button = WebDriverWait(driver, 5).until(
                EC.element_to_be_clickable((By.CSS_SELECTOR, ".btn--QDjHtErD"))
            )
            print("  ✓ 找到立即支付按钮")
        except:
            print("  尝试其他选择器...")
        
        if pay_button:
            pay_button.click()
            print("  ✓ 已点击立即支付")
        else:
            print("  尝试JS点击...")
            driver.execute_script("document.querySelector('.btn--QDjHtErD')?.click()")
        
        print("\n抢购完成！请在浏览器中完成支付验证。")
        time.sleep(60)
        
    except Exception as e:
        print(f"\n出错了: {e}")
        import traceback
        traceback.print_exc()
        driver.save_screenshot("error.png")
        print("已保存截图到 error.png")

if __name__ == "__main__":
    main()
