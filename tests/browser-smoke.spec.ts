import { test, expect } from '@playwright/test';
test('local workout and lead journey survives reload', async ({page})=>{
 await page.goto('http://127.0.0.1:4173');
 await page.getByRole('button',{name:'Generate adapted workout'}).click();
 await expect(page.getByRole('heading',{name:'Your hotel workout'})).toBeVisible();
 await page.getByRole('button',{name:'Speed to Lead',exact:true}).click();
 await page.getByLabel('Customer name').fill('Synthetic QA Customer');
 await page.getByLabel('Email',{exact:true}).fill('qa@example.invalid');
 await page.getByLabel('Service requested').fill('Synthetic QA service');
 await page.getByRole('button',{name:'Save lead'}).click();
 await page.getByLabel('Status for Synthetic QA Customer').selectOption('Booked');
 await page.reload();
 await page.getByRole('button',{name:'Speed to Lead',exact:true}).click();
 await expect(page.getByLabel('Status for Synthetic QA Customer')).toHaveValue('Booked');
 await page.getByRole('button',{name:'Draft reply'}).click();
 await expect(page.getByLabel('Response draft')).not.toBeEmpty();
});
