(function ($) {
    "use strict";

    // Submenu Dropdown Toggle
    if ($('.main-menu__list').length) {
        $('.main-menu__list .dropdown > a').append('<div class="dropdown-btn"><span class="fa fa-angle-down"></span></div>');
        $('.main-menu__list .dropdown > .dropdown-btn').on('click', function (e) {
            e.preventDefault();
            $(this).prev('ul').slideToggle(500);
            $(this).toggleClass('active');
            $(this).prev('ul').toggleClass('active');
        });
    }

    // Mobile Nav Toggler
    if ($('.mobile-nav__toggler').length) {
        $('.mobile-nav__toggler').on('click', function (e) {
            e.preventDefault();
            $('.mobile-nav__wrapper').toggleClass('expanded');
            $('body').toggleClass('locked');
        });
        $('.mobile-nav__close').on('click', function (e) {
            e.preventDefault();
            $('.mobile-nav__wrapper').removeClass('expanded');
            $('body').removeClass('locked');
        });
        $('.mobile-nav__overlay').on('click', function (e) {
            e.preventDefault();
            $('.mobile-nav__wrapper').removeClass('expanded');
            $('body').removeClass('locked');
        });
    }

    // Clone Menu to Mobile
    if ($('.main-menu__list').length && $('.mobile-nav__container').length) {
        let navContent = document.querySelector(".main-menu__list").outerHTML;
        let mobileNavContainer = document.querySelector(".mobile-nav__container");
        mobileNavContainer.innerHTML = navContent;
        let arrow = $(".mobile-nav__container .main-menu__list .dropdown > a");
        arrow.append('<div class="dropdown-btn"><span class="fa fa-angle-down"></span></div>');
        
        $('.mobile-nav__container .main-menu__list .dropdown > .dropdown-btn').on('click', function (e) {
            e.preventDefault();
            $(this).prev('ul').slideToggle(500);
            $(this).toggleClass('active');
        });
    }

    // Search Toggler
    if ($('.search-toggler').length) {
        $('.search-toggler').on('click', function (e) {
            e.preventDefault();
            $('.search-popup').toggleClass('active');
            $('body').toggleClass('locked');
        });
    }

    // Sticky Header
    if ($('.stricky-header').length) {
        var strickyScrollPos = 100;
        if ($(window).scrollTop() > strickyScrollPos) {
            $('.stricky-header').addClass('stricky-fixed');
        } else if ($(this).scrollTop() <= strickyScrollPos) {
            $('.stricky-header').removeClass('stricky-fixed');
        }
    }
    
    $(window).on('scroll', function () {
        if ($('.stricky-header').length) {
            var strickyScrollPos = 100;
            if ($(window).scrollTop() > strickyScrollPos) {
                $('.stricky-header').addClass('stricky-fixed');
            } else if ($(this).scrollTop() <= strickyScrollPos) {
                $('.stricky-header').removeClass('stricky-fixed');
            }
        }
    });

    // Swiper
    if ($('.thm-swiper__slider').length) {
        $('.thm-swiper__slider').each(function () {
            let elm = $(this);
            let options = elm.data('swiper-options');
            let thmSwiper = new Swiper(elm[0], options);
        });
    }

    // Owl Carousel
    if ($('.thm-owl__carousel').length) {
        $('.thm-owl__carousel').each(function () {
            let elm = $(this);
            let options = elm.data('owl-options');
            elm.owlCarousel(options);
        });
    }

    // Odometer
    if ($('.odometer').length) {
        $('.odometer').appear(function () {
            var odo = $(this);
            odo.html(odo.data('count'));
        });
    }

    // WOW
    if ($('.wow').length) {
        var wow = new WOW({
            boxClass: 'wow', 
            animateClass: 'animated', 
            offset: 250, 
            mobile: true, 
            live: true 
        });
        wow.init();
    }
    
    // Jarallax
    if ($('.jarallax').length) {
        $('.jarallax').jarallax({
            speed: 0.2
        });
    }
    
    // Scroll to Top
    if ($('.scroll-to-target').length) {
        $(".scroll-to-target").on('click', function (e) {
            e.preventDefault();
            var target = $(this).attr('data-target');
            $('html, body').animate({
                scrollTop: $(target).offset().top
            }, 1000);
        });
    }

    $(window).on('scroll', function () {
        if ($('.scroll-to-top').length) {
            var strickyScrollPos = 100;
            if ($(window).scrollTop() > strickyScrollPos) {
                $('.scroll-to-top').fadeIn(500);
            } else if ($(this).scrollTop() <= strickyScrollPos) {
                $('.scroll-to-top').fadeOut(500);
            }
        }
    });

    // Preloader
    $(window).on('load', function () {
        if ($('.preloader').length) {
            $('.preloader').fadeOut('slow');
        }
    });

})(jQuery);
