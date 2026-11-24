import { Component } from '@angular/core';
import { ButtonModule } from 'primeng/button';
import { RippleModule } from 'primeng/ripple';

@Component({
    selector: 'hero-widget',
    imports: [ButtonModule, RippleModule],
    template: `
        <div
            id="hero"
            class="pt-6 px-6 lg:px-20 pb-16 md:pb-24 overflow-hidden"
            style="background: linear-gradient(0deg, rgba(255, 255, 255, 0.2), rgba(255, 255, 255, 0.2)), radial-gradient(77.36% 256.97% at 77.36% 57.52%, rgb(238, 239, 175) 0%, rgb(195, 227, 250) 100%); clip-path: ellipse(150% 87% at 93% 13%)"
        >
            <div class="mx-6 md:mx-20 mt-0 md:mt-6 grid grid-cols-12 gap-8 items-center">
                <div class="col-span-12 lg:col-span-5">
                    <h1 class="text-5xl font-bold text-gray-900 leading-tight dark:!text-gray-700"><span class="font-light block">Eu sem integer</span>eget magna fermentum</h1>
                    <p class="font-normal text-xl leading-normal mt-4 text-gray-700 dark:text-gray-700">Sed blandit libero volutpat sed cras. Fames ac turpis egestas integer. Placerat in egestas erat...</p>
                    <div class="flex flex-wrap gap-3 mt-8">
                        <button pButton pRipple [rounded]="true" type="button" label="Get Started" class="text-xl! px-4!"></button>
                        <a pButton pRipple [rounded]="true" [outlined]="true" href="#features" label="See features" class="text-xl! px-4! text-emerald-800! border-emerald-600!"></a>
                    </div>
                </div>
                <div class="col-span-12 lg:col-span-7 flex justify-center lg:justify-end">
                    <img src="/images/landing/screen-1.png" alt="Hero Image" class="w-9/12 lg:w-full" />
                </div>
            </div>
        </div>
    `
})
export class HeroWidget {}
