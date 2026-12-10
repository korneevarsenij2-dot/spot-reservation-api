async def send_order_confirmation_email(email: str, order_id: int):

    print(F"Отправка письма на {email}")
    import asyncio
    await asyncio.sleep(2)
    print(f"письма для заказа {order_id} успешно отправлен")