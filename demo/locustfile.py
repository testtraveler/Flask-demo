from locust import HttpUser, task, between
import random
import string

class RoleUser(HttpUser):
    wait_time = between(1, 3)  # 模拟用户思考时间

    @task(5)  # 权重5：模拟更频繁的读操作
    def get_roles(self):
        self.client.get("/roles")

    @task(3)  # 权重3：中等频率的写操作
    def add_role(self):
        role_name = "test_role_" + "".join(random.sample(string.ascii_letters, 5))
        self.client.post(
            "/add_role",
            json={"role_name": role_name},
            headers={"Content-Type": "application/json"}
        )

    @task(2)  # 权重2：低频删除操作（需提前准备测试数据）
    def delete_role(self):
        # 假设存在ID为1~100的测试角色（需提前创建）
        role_id = random.randint(1, 100)
        self.client.post(f"/delete_role/{role_id}")
