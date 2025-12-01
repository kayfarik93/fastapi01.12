from fastapi import APIRouter, Response, Request
from pydantic import BaseModel, Field
from typing import List
from app.db.crud import (
    create_product,
    get_all_product,
    get_product_by_id,
    get_product_by_title,
    create_order,
    get_order_by_id,
    get_all_order,
    update_order_status
)
router = APIRouter()


class ProductModel(BaseModel):
    title: str = Field(..., min_length=2, max_length=100)
    desc: str = Field(..., min_length=5)
    price: float = Field(..., gt=0)
    image_url: str


class OrderItemModel(BaseModel):
    product_id: int
    quantity: int = Field(default=1, gt=0)


class OrderCreateModel(BaseModel):
    user_id: int
    items: List[OrderItemModel]


@router.post("/product/add")
async def product_add(data: ProductModel):
    return await create_product(data.title, data.desc, data.price, data.image_url)


@router.get("/products")
async def get_product(order_by, direction):
    return await get_all_product(order_by, direction)


@router.get("/product/{product_id}")
async def get_product(product_id: int):
    return await get_product_by_id(product_id)


@router.get("/product/search/{title}")
async def get_product_title(title: str):
    return await get_product_by_title(title)


@router.get("/orders")
async def get_orders():
    return await get_all_order()


@router.get("/orders/{orders_id}")
async def get_orders(orders_id: int):
    return await get_order_by_id(orders_id)


@router.post("/order/add")
async def order_add(data: OrderCreateModel):
    return await create_order(data.user_id, [item.model_dump() for item in data.items])


@router.post("/webhook/fondy")
async def fondy_callback(request: Request):
    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type:
        data = await request.json()
    elif "application/x-www-form-urlencoded" in content_type:
        form_data = await request.form()
        data = dict(form_data)
    else:
        return Response(status_code=400, content="Unsupported content type")

    fondy_order_id = data.get("order_id")
    order_id = int(fondy_order_id.split("_")[1])

    if data.get("order_status") == "approved":
        await update_order_status(order_id, "done")
    else:
        await update_order_status(order_id, "fail")



"""from app.db.models import Product
from app.db.connect import async_session
async def seed_products():
    fake_data = [
        ("Кожаный ремень", "Качественный кожаный ремень ручной работы.", 49.99, "https://bagtone.ua/18935-large_default/muzhskoj-kozhanyj-remen-christof-temno-korichnevyj.jpg"),
        ("Сумка через плечо", "Практичная сумка на каждый день.", 79.90, "https://yozone.com.ua/image/cache/catalog/sumka_cherez_pleche/london_s245/muzhskaya_sumka_chernaya_london_s245-1000x1000.jpg"),
        ("Кепка UrbanStyle", "Стильная кепка для города и отдыха.", 25.50, "https://bagman.ua/image/cache/data/products/Kyiv%20Capitals/KC-US-Cap-black/61554-006155430032-800x800watermark.jpg"),
        ("Термокружка", "Держит тепло до 12 часов, объём 500 мл.", 19.99, "https://alleo.com.ua/Media/alleo/termokruzhka-460-ml-golubaya-_7.jpg"),
        ("Рюкзак Explorer", "Надёжный туристический рюкзак объёмом 30 л.", 89.00, "https://cdn.kasta.ua/image/1035/s3/supplier_content/959029529/0dc6581cbc965eeff7f5b43fd1841419/0e462b034ccd9a8cc97673cb77a9a55e.jpeg")
    ]
    async with async_session() as session:
        for title, desc, price, img in fake_data:
            session.add(Product(title=title, desc=desc, price=price, image_url=img))
        await session.commit()"""


# @router.put("/users/{user_id}")
# async def update_user_data(user_id: int, data: UserModel):
#     return await update_user(user_id, data.name, data.email)


# @router.delete("/users/{user_id}")
# async def delete_user_data(user_id: int):
#     return await delete_user(user_id)