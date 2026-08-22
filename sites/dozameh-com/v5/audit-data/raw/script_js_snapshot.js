$(document).ready(function () {
    $('.slider').owlCarousel({
        items: 1,
        loop: true,
        nav:true,
        margin: 10,
        autoplay: true,
        autoplayTimeout: 5000,
        autoplayHoverPause: true,
        navText: ["<i class=\"fa fa-angle-left\"></i>","<i class=\"fa fa-angle-right\"></i>"]
    });

    $('.review-wrapper').owlCarousel({
        items: 1,
        loop: true,
        nav:true,
        margin: 10,
        autoplay: true,
        autoplayTimeout: 3000,
    });

    $('#partners').owlCarousel({
        loop:true,
        items:6,
        margin:10,
        autoplay: true,
        autoplayTimeout: 3000,
        nav:true,
         responsive:{
        0:{
            items:1,
            nav:true
        },
        600:{
            items:3,
            nav:false
        },
        1000:{
            items:5,
            nav:true,
        }
    }

    });
    
   /* $('#submit').click(function(){
        $('#popup').modal('hide');
    });*/
    
    $(document).on('af_complete', function(event, response) {
    var form = response.form;
    // Если у формы определённый id
    if (form.attr('id') == 'orderCall' && response.success) {
        // Скрываем её!
        $('#popup').modal('hide');
    }
    // Иначе печатаем в консоль весь ответ
    else {
        console.log(response)
    }
});
});