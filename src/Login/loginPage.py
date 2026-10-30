from playwright.async_api import Page ,Locator

class LoginPage:
    def __init__(self,page:Page):
        self.page = page
        self.email :Locator = page.locator('input[name="email"]')
        self.password: Locator = page.locator('input[name="password"]')
        self.submit: Locator = page.locator('button:has-text("Entrar")')
    #Funcao para fazer o login 
    async def fazer_login(self, email: str, password: str):
        await self.email.fill(email)
        await self.password.fill(password)
        await self.submit.click()
    
    async def open(self,url:str):
        await self.page.goto(url)