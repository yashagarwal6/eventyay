/*globals $, Morris*/
document.addEventListener('DOMContentLoaded', () => {
    const chart = document.getElementById('quota_chart');
    if (!chart) {
        return;
    }

    const colors = {
        paid: '#0044CC',
        orders: '#0044CC',
        pending: '#0088CC',
        vouchers: '#BD362F',
        carts: '#F89406',
        available: '#51A351'
    };
    const data = JSON.parse(document.getElementById('quota-chart-data').textContent);
    chart.style.height = '250px';
    new Morris.Donut({
        element: chart.id,
        data,
        resize: true,
        colors: data.map(row => colors[row.category])
    });
});

$(function () {
    if (!$("input[name=productvars]").length) {
        return;
    }
    var autofill = ($("#id_name").val() === "");

    $("#id_name").on("change keyup keydown keypress", function () {
        autofill = false;
    })

    $("input[name=productvars]").change(function () {
        if (autofill) {
            var names = [];
            $("input[name=productvars]:checked").each(function () {
                names.push($.trim($(this).closest("label").text()))
            });
            $("#id_name").val(names.join(', '));
        }
    });
});
