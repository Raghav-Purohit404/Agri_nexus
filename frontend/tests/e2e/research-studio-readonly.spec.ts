import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { test, expect } from '@playwright/test';

test('live property overview and research studio navigation', async ({page}, info)=>{
  const credentials=readFileSync(resolve(process.cwd(),'..','.env.local-credentials'),'utf8');
  const password=credentials.split(/\r?\n/).find(line=>line.startsWith('FARM_TWIN_DEMO_FARMER_PASSWORD='))?.split('=').slice(1).join('=');
  if(!password)throw new Error('Local demo password is unavailable.');
  await page.goto('/');
  await page.getByLabel('Password').fill(password);
  await page.getByRole('button',{name:'Open demo workspace'}).click();
  await expect(page.getByRole('heading',{name:'Explore your plots'})).toBeVisible();
  const plots=page.locator('.overview-plot');
  expect(await plots.count()).toBeGreaterThan(0);
  await plots.last().click();
  await expect(plots.last()).toHaveAttribute('aria-pressed','true');
  await page.getByRole('button',{name:/FPO advance allocation/}).click();
  await expect(page.getByRole('button',{name:/FPO advance allocation/})).toHaveAttribute('aria-pressed','true');
  await expect(page.getByLabel('Run profile')).toBeVisible();
  await page.screenshot({path:resolve(process.cwd(),'..','tmp','pdfs','final-books','live-'+info.project.name+'.png')});
});
