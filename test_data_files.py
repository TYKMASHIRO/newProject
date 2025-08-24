"""
测试数据文件生成器
生成CSV、JSON、Excel格式的测试数据
"""

import csv
import json
import pandas as pd
import random
from datetime import datetime, timedelta

def generate_test_data(num_records=5):
    """生成测试数据"""
    
    # 示例数据池
    first_names = ['张', '李', '王', '刘', '陈', '杨', '赵', '黄', '周', '吴']
    last_names = ['伟', '芳', '娜', '秀英', '敏', '静', '丽', '强', '磊', '洋']
    
    companies = ['科技有限公司', '互联网集团', '软件开发公司', '数据科技', '智能科技', 
                 '创新科技', '未来科技', '云计算公司', 'AI研究院', '大数据中心']
    
    positions = ['软件工程师', '产品经理', '数据分析师', '设计师', '项目经理', 
                 '销售经理', '市场专员', '运营总监', '技术总监', '人力资源']
    
    cities = ['北京市朝阳区', '上海市浦东新区', '广州市天河区', '深圳市南山区', 
              '杭州市西湖区', '成都市高新区', '武汉市洪山区', '南京市鼓楼区']
    
    educations = ['高中', '大专', '本科', '硕士', '博士']
    
    data = []
    
    for i in range(num_records):
        # 生成随机数据
        name = random.choice(first_names) + random.choice(last_names)
        age = random.randint(22, 60)
        gender = random.choice(['男', '女'])
        phone = '1' + ''.join([str(random.randint(0, 9)) for _ in range(10)])
        email = f"{chr(97 + i)}{''.join([chr(97 + random.randint(0, 25)) for _ in range(5)])}@example.com"
        address = random.choice(cities) + f"XX路{random.randint(1, 999)}号"
        company = random.choice(companies)
        position = random.choice(positions)
        education = random.choice(educations)
        
        # 生成出生日期（基于年龄）
        today = datetime.now()
        birth_year = today.year - age
        birthdate = f"{birth_year}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
        
        # 生成身份证号（模拟）
        id_number = f"{random.randint(110000, 659999)}{birth_year}{random.randint(1, 12):02d}{random.randint(1, 28):02d}{random.randint(1000, 9999)}"
        
        # 备注信息
        remarks = f"这是第{i+1}条测试数据，用于自动填充测试"
        
        record = {
            '姓名': name,
            '年龄': age,
            '性别': gender,
            '电话': phone,
            '邮箱': email,
            '地址': address,
            '公司': company,
            '职位': position,
            '教育程度': education,
            '出生日期': birthdate,
            '身份证号': id_number,
            '备注': remarks
        }
        
        data.append(record)
    
    return data

def save_as_csv(data, filename='test_data.csv'):
    """保存为CSV格式"""
    with open(filename, 'w', encoding='utf-8-sig', newline='') as f:
        if data:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
    print(f"✓ CSV文件已保存: {filename}")

def save_as_json(data, filename='test_data.json'):
    """保存为JSON格式"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✓ JSON文件已保存: {filename}")

def save_as_excel(data, filename='test_data.xlsx'):
    """保存为Excel格式"""
    df = pd.DataFrame(data)
    df.to_excel(filename, index=False, engine='openpyxl')
    print(f"✓ Excel文件已保存: {filename}")

def create_test_files():
    """创建所有格式的测试文件"""
    print("正在生成测试数据...")
    test_data = generate_test_data(10)  # 生成10条测试数据
    
    print("\n生成的数据示例：")
    print(json.dumps(test_data[0], ensure_ascii=False, indent=2))
    
    print("\n正在保存测试文件...")
    save_as_csv(test_data)
    save_as_json(test_data)
    save_as_excel(test_data)
    
    print("\n✓ 所有测试文件已生成完成！")
    print("\n文件列表：")
    print("  - test_data.csv")
    print("  - test_data.json")
    print("  - test_data.xlsx")
    print("  - test_form.html (需要单独保存HTML文件)")
    
    return test_data

if __name__ == "__main__":
    create_test_files()